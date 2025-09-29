from discord.ext import commands
from discord import app_commands
import discord

class EconomyCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(description='ガチャを1回引く（コスメ/称号/バッジ）')
    async def gacha(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        item = await self.bot.db.roll_cosmetic(interaction.user.id)
        await interaction.followup.send(f'🎉 You pulled **{item}**', ephemeral=True)

    @app_commands.command(description='自分の所持品を表示')
    async def inventory(self, interaction: discord.Interaction):
        items = await self.bot.db.list_cosmetics(interaction.user.id)
        await interaction.response.send_message('Your items: ' + ', '.join(items) if items else 'No items.', ephemeral=True)

    @app_commands.command(description='装備を変更（称号/フレーム/カード裏など）')
    async def equip(self, interaction: discord.Interaction, item: str):
        ok = await self.bot.db.equip(interaction.user.id, item)
        await interaction.response.send_message('Equipped.' if ok else 'Not owned.', ephemeral=True)

    @app_commands.command(description='ランキング（ELO上位）')
    async def leaderboard(self, interaction: discord.Interaction):
        rows = await self.bot.db.top_elo(limit=10)
        desc = '
'.join([f'{i+1}. <@{r[0]}> — {r[1]}' for i, r in enumerate(rows)])
        await interaction.response.send_message(embed=discord.Embed(title='Leaderboard', description=desc or 'Empty'))