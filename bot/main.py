
import time
import logging

import discord
from discord.ext import commands

from bot import database
from bot.config import (
    BOT_TOKEN,
    BOT_PREFIX,
    BOT_NAME,
    LOG_LEVEL,
    LOG_FILE,
    ADMIN_ID,
)
from bot.embeds import (
    ping_embed,
    uptime_embed,
    help_embed,
    error_embed,
)
from bot.permissions import (
    admin_only,
    register_user,
)


# ============================================================
# LOGGING
# ============================================================

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("hfx-vps-manager")


# ============================================================
# BOT CONFIGURATION
# ============================================================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix=BOT_PREFIX,
    intents=intents,
    help_command=None,
    case_insensitive=True
)

START_TIME = time.time()


# ============================================================
# BOT EVENTS
# ============================================================

@bot.event
async def on_ready():
    """Called when the bot successfully connects."""

    logger.info(
        "%s connected as %s",
        BOT_NAME,
        bot.user
    )

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="LXC VPS Management"
        )
    )

    # Register the main administrator
    if bot.user:
        database.add_user(
            discord_id=ADMIN_ID,
            username="HFX Main Administrator",
            is_admin=True
        )

    print("=" * 45)
    print(f"{BOT_NAME} is online!")
    print(f"Bot ID: {bot.user.id if bot.user else 'Unknown'}")
    print("=" * 45)


@bot.event
async def on_message(message: discord.Message):
    """Process messages and register users."""

    if message.author.bot:
        return

    try:
        await register_user(message.author)
    except Exception:
        logger.exception("Failed to register Discord user")

    await bot.process_commands(message)


@bot.event
async def on_command_error(
    ctx: commands.Context,
    error: commands.CommandError
):
    """Handle command errors."""

    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            embed=error_embed(
                "Missing Argument",
                f"Please provide the required argument: `{error.param.name}`"
            )
        )
        return

    if isinstance(error, commands.BadArgument):
        await ctx.send(
            embed=error_embed(
                "Invalid Argument",
                "Please check the command arguments and try again."
            )
        )
        return

    if isinstance(error, commands.CheckFailure):
        await ctx.send(
            embed=error_embed(
                "Permission Denied",
                "You do not have permission to use this command."
            )
        )
        return

    logger.error(
        "Command error: %s",
        error,
        exc_info=error
    )

    await ctx.send(
        embed=error_embed(
            "Command Error",
            "An unexpected error occurred. Please contact the administrator."
        )
    )


# ============================================================
# BASIC COMMANDS
# ============================================================

@bot.command(name="ping")
async def ping_command(ctx: commands.Context):
    """Check bot latency."""

    latency = bot.latency * 1000

    await ctx.send(
        embed=ping_embed(latency)
    )


@bot.command(name="uptime")
async def uptime_command(ctx: commands.Context):
    """Show bot process uptime."""

    elapsed = int(time.time() - START_TIME)

    days, remainder = divmod(elapsed, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    uptime = (
        f"{days}d {hours}h {minutes}m {seconds}s"
    )

    await ctx.send(
        embed=uptime_embed(uptime)
    )


@bot.command(name="help")
async def help_command(ctx: commands.Context):
    """Show the command help menu."""

    await ctx.send(
        embed=help_embed()
    )


@bot.command(name="prefix")
async def prefix_command(ctx: commands.Context):
    """Show current command prefix."""

    await ctx.send(
        embed=discord.Embed(
            title="⚙️ Current Prefix",
            description=f"Your command prefix is `{BOT_PREFIX}`",
            color=discord.Color.blurple()
        )
    )


@bot.command(name="set-prefix")
@admin_only()
async def set_prefix_command(
    ctx: commands.Context,
    new_prefix: str
):
    """Change the bot prefix."""

    if len(new_prefix) > 5:
        await ctx.send(
            embed=error_embed(
                "Invalid Prefix",
                "The prefix cannot be longer than 5 characters."
            )
        )
        return

    await ctx.send(
        embed=discord.Embed(
            title="Prefix Configuration",
            description=(
                "Changing the prefix dynamically is not enabled yet.\n"
                "Update `BOT_PREFIX` in your `.env` file and restart the bot."
            ),
            color=discord.Color.orange()
        )
    )


# ============================================================
# STARTUP
# ============================================================

async def setup_hook():
    """Initialize database before connecting to Discord."""

    database.initialize_database()

    logger.info("Database initialized")


bot.setup_hook = setup_hook


def main():
    """Start the Discord bot."""

    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN is missing. Configure your .env file."
        )

    bot.run(BOT_TOKEN)


if __name__ == "__main__":
    main()
