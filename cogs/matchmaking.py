import os
import asyncio
import random
import discord
from discord.ext import commands
from discord import app_commands
from utils.perms import ensure_match_category, create_private_channel
from storage.db import Difficulty

class MatchmakingCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.lobbies: dict[int, int] = {}  # guild_id -> channel_id (waiting room)

    @app_commands.command(description='Choose mode: Bot or Player')
    @app_commands.describe(mode='bot=vs AI, player=match with someone')
    @app_commands.choices(mode=[
        app_commands.Choice(name='bot', value='bot'),
        app_commands.Choice(name='player', value='player'),
    ])
    async def mode(self, inter action: discord.Interaction, mode: app_commands.Choice[str]):
        if mode.value == 'player':
            view = _MatchView()
            await interaction.response.send_message('**WANNA FIGHT WITH ME?**', view=view, ephemeral=True)
        else:
            # bot fight → choose difficulty
            view = _DifficultyView()
            await interaction.response.send_message('Choose AI difficulty', view=view, ephemeral=True)

class _MatchView(discord.ui.View):
    def __init__(self, timeout=60):
        super().__init__(timeout=timeout)
        self.add_item(discord.ui.Button(label='WANNA FIGHT WITH ME?', style=discord.ButtonStyle.success, custom_id='start_match'))

    @discord.ui.button(label='Find Player', style=discord.ButtonStyle.primary)
    async def find_player(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Minimal quick-match: create a lobby message others can click
        lobby = discord.Embed(title='Matchmaking', description=f'{interaction.user.mention} is looking for a match. Click to join!')
        view = _JoinView(challenger_id=interaction.user.id)
        await interaction.response.send_message(embed=lobby, view=view)

class _JoinView(discord.ui.View):
    def __init__(self, challenger_id: int, timeout=120):
        super().__init__(timeout=timeout)
        self.challenger_id = challenger_id

    @discord.ui.button(label='Join Match', style=discord.ButtonStyle.success)
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        challenger = interaction.guild.get_member(self.challenger_id)
        if not challenger or challenger.id == interaction.user.id:
            return await interaction.response.send_message('Invalid challenger.', ephemeral=True)
        # Create private match channel for both players
        cat = await ensure_match_category(interaction.guild)
        chan = await create_private_channel(cat, name=f'daifugo-{challenger.name}-vs-{interaction.user.name}', members=[challenger, interaction.user])
        await interaction.response.send_message(f'Match created: {chan.mention}', ephemeral=True)
        await chan.send(f'{challenger.mention} vs {interaction.user.mention} — Match begins! Use `/start_game` to deal cards.')

class _DifficultyView(discord.ui.View):
    def __init__(self, timeout=60):
        super().__init__(timeout=timeout)
        for name in ['Beginner','Normal','Hard','Elite','Legend']:
            self.add_item(discord.ui.Button(label=name, style=discord.ButtonStyle.secondary, custom_id=f'diff_{name.lower()}'))

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return True

    @discord.ui.button(label='Secret: Ghost', style=discord.ButtonStyle.danger, custom_id='diff_ghost')
    async def ghost(self, interaction: discord.Interaction, button: discord.ui.Button):
        # unlock check
        wins = await interaction.client.db.get_legend_wins(interaction.user.id)
        if wins < 10:
            return await interaction.response.send_message('Ghost unlocks after **10 Legend wins**.', ephemeral=True)
        # create AI match channel
        cat = await ensure_match_category(interaction.guild)
        chan = await create_private_channel(cat, name=f'daifugo-ghost-{interaction.user.name}', members=[interaction.user])
        await interaction.response.send_message(f'Ghost match created: {chan.mention}', ephemeral=True)
        await chan.send(f'{interaction.user.mention} vs **GHOST** — Use `/start_game ai:ghost` to begin.')