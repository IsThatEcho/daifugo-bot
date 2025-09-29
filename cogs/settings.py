from discord.ext import commands
from discord import app_commands
import discord
from storage.db import DB
from game.rules_advanced import FullRulesOptions

class SettingsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(description='部屋のルールとタイマーを設定（管理者/部屋主のみ）')
    @app_commands.describe(
        yagiri='矢切 (default: true)',
        eight_cut='8切り (default: true)',
        stairs='階段 (default: true)',
        kakumei='革命 (default: true)',
        suit_lock='スート縛り (default: true)',
        burn='場焼き(同Rank4枚やJokerで流し) (default: true)',
        turn_seconds='1手あたりの秒数(例:20)',
        total_minutes='各自の総持ち時間(分, 0で無効)'
    )
    async def room_settings(self, interaction: discord.Interaction,
                            yagiri: bool | None = None,
                            eight_cut: bool | None = None,
                            stairs: bool | None = None,
                            kakumei: bool | None = None,
                            suit_lock: bool | None = None,
                            burn: bool | None = None,
                            turn_seconds: int | None = None,
                            total_minutes: int | None = None):
        await interaction.response.defer(ephemeral=True)
        opts = await self.bot.db.get_room_rules(interaction.channel.id)
        if not opts:
            opts = FullRulesOptions()
        if yagiri is not None: opts.yagiri = yagiri
        if eight_cut is not None: opts.eight_cut = eight_cut
        if stairs is not None: opts.stairs = stairs
        if kakumei is not None: opts.kakumei = kakumei
        if suit_lock is not None: opts.suit_lock = suit_lock
        if burn is not None: opts.burn = burn
        if turn_seconds is not None: opts.turn_seconds = max(5, min(120, turn_seconds))
        if total_minutes is not None: opts.total_minutes = max(0, min(120, total_minutes))
        await self.bot.db.save_room_rules(interaction.channel.id, opts)
        await interaction.followup.send(f'✅ ルーム設定を更新しました: {opts}', ephemeral=True)