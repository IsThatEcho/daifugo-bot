import discord
from discord.ext import commands
from discord import app_commands
from typing import List
from game.cards import Card

class SecureUICog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.selections: dict[tuple[int,int], list[int]] = {}  # (channel_id, user_id) -> hand indices

    @app_commands.command(description='自分の手札をエフェメラルUIで開く（秘匿）')
    async def hand(self, interaction: discord.Interaction):
        engine = interaction.client.get_cog('PlayCog').matches.get(interaction.channel.id) if interaction.client.get_cog('PlayCog') else None
        if not engine:
            return await interaction.response.send_message('No active match.', ephemeral=True)
        hand = engine.hands.get(interaction.user.id)
        if not hand:
            return await interaction.response.send_message('No hand.', ephemeral=True)
        options = []
        for i, c in enumerate(sorted(hand, key=lambda x: x.strength())):
            label = f'{i+1}: {c.key}'
            options.append(discord.SelectOption(label=label, value=str(i)))
        view = _HandSelectView(self, interaction.channel.id, interaction.user.id, options)
        await interaction.response.send_message('Select your cards (multi-select allowed), then press **Commit**.', view=view, ephemeral=True)

class _HandSelectView(discord.ui.View):
    def __init__(self, parent: SecureUICog, channel_id: int, user_id: int, options: List[discord.SelectOption]):
        super().__init__(timeout=60)
        self.parent = parent
        self.channel_id = channel_id
        self.user_id = user_id
        self.add_item(_MultiSelect(options))

    @discord.ui.button(label='Commit Play', style=discord.ButtonStyle.success)
    async def commit(self, interaction: discord.Interaction, button: discord.ui.Button):
        sel = self.parent.selections.get((self.channel_id, self.user_id), [])
        if not sel:
            return await interaction.response.send_message('No cards selected.', ephemeral=True)
        engine = interaction.client.get_cog('PlayCog').matches.get(self.channel_id) if interaction.client.get_cog('PlayCog') else None
        if not engine:
            return await interaction.response.send_message('No active match.', ephemeral=True)
        ok, msg = await engine.play_cards(interaction.user, [int(x) for x in sel])
        await interaction.response.send_message(msg, ephemeral=True)

class _MultiSelect(discord.ui.Select):
    def __init__(self, options: List[discord.SelectOption]):
        super().__init__(placeholder='Pick 1+ cards', min_values=1, max_values=min(5, len(options)), options=options)

    async def callback(self, interaction: discord.Interaction):
        cog: SecureUICog = interaction.client.get_cog('SecureUICog')
        # store temporary selection (not committed)
        cog.selections[(interaction.channel.id, interaction.user.id)] = self.values
        await interaction.response.send_message(f'Selected: {", ".join(self.values)}', ephemeral=True)