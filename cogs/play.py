import os
import time
import asyncio
import random
import discord
from discord.ext import commands
from discord import app_commands

from game.engine import MatchEngine
from game.daifugo import DaifugoRuleset
from storage.db import Difficulty

class PlayCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.matches: dict[int, MatchEngine] = {}  # channel_id -> engine

    @app_commands.command(description='Start a Daifugō game in this channel')
    @app_commands.describe(ai='Empty (PvP) or difficulty for AI opponent', rules='Optional ruleset keywords, comma-separated (e.g. "yagiri,8-cut")')
    @app_commands.choices(ai=[
        app_commands.Choice(name='(none – PvP)', value=''),
        app_commands.Choice(name='Beginner', value='beginner'),
        app_commands.Choice(name='Normal', value='normal'),
        app_commands.Choice(name='Hard', value='hard'),
        app_commands.Choice(name='Elite', value='elite'),
        app_commands.Choice(name='Legend', value='legend'),
        app_commands.Choice(name='Ghost (secret)', value='ghost'),
    ])
    async def start_game(self, interaction: discord.Interaction, ai: app_commands.Choice[str] | None = None, rules: str | None = None):
        await interaction.response.defer(thinking=True)
        chan = interaction.channel
        members = [m for m in chan.members if not m.bot]
        if not members:
            return await interaction.followup.send('No human players in this channel.')

        ruleset = DaifugoRuleset.from_keywords(rules or '')
        engine = MatchEngine(channel=chan, players=members, ruleset=ruleset, db=self.bot.db, ai=ai.value if ai else None)
        self.matches[chan.id] = engine
        await engine.setup()
        await engine.deal()
        await engine.show_hands()
        await interaction.followup.send('Game started. Use `/playcard index:NUMBER` to play, `/sort_hand` to sort, `/pass` to pass.')

    @app_commands.command(description='Play a card by index (1..13 etc.)')
    async def playcard(self, interaction: discord.Interaction, index: int):
        engine = self.matches.get(interaction.channel.id)
        if not engine:
            return await interaction.response.send_message('No active match here.', ephemeral=True)
        ok, msg = await engine.play_card(interaction.user, index)
        await interaction.response.send_message(msg, ephemeral=not ok)

    @app_commands.command(description='Sort your hand (left small → right big; Joker highest)')
    async def sort_hand(self, interaction: discord.Interaction):
        engine = self.matches.get(interaction.channel.id)
        if not engine:
            return await interaction.response.send_message('No active match.', ephemeral=True)
        await engine.sort_hand(interaction.user)
        await interaction.response.send_message('Sorted your hand.', ephemeral=True)

    @app_commands.command(description='Pass your turn')
    async def pass_(self, interaction: discord.Interaction):
        engine = self.matches.get(interaction.channel.id)
        if not engine:
            return await interaction.response.send_message('No active match.', ephemeral=True)
        ok, msg = await engine.pass_turn(interaction.user)
        await interaction.response.send_message(msg, ephemeral=not ok)
