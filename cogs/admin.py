import discord
from discord.ext import commands
from discord import app_commands

class AdminCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(description='Admin: reset ELO/hidden unlocks for a user')
    @app_commands.describe(user='Target member')
    async def admin_reset(self, interaction: discord.Interaction, user: discord.Member):
        if interaction.user.id != interaction.client.owner_id and interaction.user.id != interaction.client.get_cog('AdminCog').bot.owner_id:
            return await interaction.response.send_message('No permission.', ephemeral=True)
        await self.bot.db.reset_user(user.id)
        await interaction.response.send_message(f'Reset data for {user.mention}', ephemeral=True)
