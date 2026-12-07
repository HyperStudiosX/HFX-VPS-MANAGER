from discord.ext import commands


EXTENSIONS = (
    "bot.commands.user",
    "bot.commands.vps",
    "bot.commands.help",
    "bot.commands.ports",
    "bot.commands.system",
    "bot.commands.invites",
    "bot.commands.vps_admin",
    "bot.commands.snapshots",
    "bot.commands.diagnostics",
    "bot.commands.security",
)


async def load_command_extensions(bot: commands.Bot) -> None:
    """Load all HFX VPS Manager command extensions."""
    for extension in EXTENSIONS:
        await bot.load_extension(extension)
