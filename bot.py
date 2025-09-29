import os
import asyncio
import logging
from dotenv import load_dotenv

import discord
from discord import app_commands
from discord.ext import commands

from storage.db import DB
from game.daifugo import DaifugoRuleset

load_dotenv()

INTENTS = discord.Intents.default()
INTENTS.members = True
INTENTS.message_content = False

LOG_LEVEL = logging.INFO
logging.basicConfig(level=LOG_LEVEL, format='[%(levelname)s] %(name)s: %(message)s')
log = logging.getLogger('bot')

GUILD_ID = int(os.getenv('GUILD_ID') or 0) or None
OWNER_ID = int(os.getenv('OWNER_ID') or 0) or None

class DaifugoBot(commands.Bot):
    def __init__(self):
         super().__init__(command_prefix='!', intents=INTENTS, application_id=None)
        self.synced = False
        self.db: DB | None = None

    async def setup_hook(self):
        # database
        self.db = DB('daifugo.db')
        await self.db.init()

        # cogs
        from cogs.admin import AdminCog
        from cogs.matchmaking import MatchmakingCog
        from cogs.play import PlayCog

        await self.add_cog(AdminCog(self))
        await self.add_cog(MatchmakingCog(self))
        await self.add_cog(PlayCog(self))

        # sync commands
        if not self.synced:
            if GUILD_ID:
                guild = discord.Object(id=GUILD_ID)
                await self.tree.sync(guild=guild)
                log.info('Slash commands synced to guild %s', GUILD_ID)
            else:
                await self.tree.sync()
                log.info('Slash commands synced globally')
            self.synced = True

    async def on_ready(self):
        log.info('Logged in as %s (%s)', self.user, self.user.id)
        await self.change_presence(activity=discord.Game(name='Daifugō Arena'))

bot = DaifugoBot()

# Simple ping for health
@bot.tree.command(description='Ping')
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! {bot.latency*1000:.1f} ms", ephemeral=True)

if __name__ == '__main__':
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        raise RuntimeError('DISCORD_TOKEN is not set in .env')
    bot.run(token)
