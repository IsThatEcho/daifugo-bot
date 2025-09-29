import discord 

async def ensure_match_category(guild: discord.Guild) -> discord.CategoryChannel:
    cat = discord.utils.get(guild.categories, name='Daifugō Matches')
    if not cat:
        cat = await guild.create_category('Daifugō Matches', reason='Create match area')
    return cat

async def create_private_channel(category: discord.CategoryChannel, name: str, members: list[discord.Member]) -> discord.TextChannel:
    overwrites = {category.guild.default_role: discord.PermissionOverwrite(read_messages=False)}
    for m in members:
        overwrites[m] = discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True)
    chan = await category.create_text_channel(name=name[:95], overwrites=overwrites)
    return chan