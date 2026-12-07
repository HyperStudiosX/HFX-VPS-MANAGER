import logging
import time

import discord
from discord.ext import commands

from bot.config import (
    BOT_TOKEN,
    BOT_PREFIX,
    ADMIN_ID,
    BOT_NAME,
    LOG_LEVEL,
)
from bot import database
from bot.permissions import register_user
from bot.commands.loader import load_command_extensions


logging.basicConfig(
    level=getattr(logging, str(LOG_LEVEL).upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("hfx-vps-manager")
START_TIME = time.monotonic()


class HFXBot(commands.Bot):
    async def setup_hook(self) -> None:
        database.initialize_database()
        await load_command_extensions(self)
        logger.info("Command extensions loaded.")


intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = HFXBot(
    command_prefix=BOT_PREFIX,
    intents=intents,
    help_command=None,
)


@bot.event
async def on_ready() -> None:
    if bot.user is None:
        return

    await bot.change_presence(
        activity=discord.Game(name=f"{BOT_PREFIX}help | HFX VPS MANAGER")
    )

    logger.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author.bot:
        return

    try:
        await register_user(message.author)
    except Exception:
        logger.exception("Could not register Discord user.")

    await bot.process_commands(message)


@bot.command(name="ping")
async def ping_command(ctx: commands.Context) -> None:
    latency_ms = round(bot.latency * 1000)

    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Bot latency: **{latency_ms} ms**",
        color=discord.Color.green(),
    )
    await ctx.send(embed=embed)


@bot.command(name="uptime")
async def uptime_command(ctx: commands.Context) -> None:
    elapsed = int(time.monotonic() - START_TIME)

    days, remainder = divmod(elapsed, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    embed = discord.Embed(
        title="⏱️ Bot Uptime",
        description=(
            f"**{days}d {hours}h {minutes}m {seconds}s**"
        ),
        color=discord.Color.blurple(),
    )
    await ctx.send(embed=embed)


@bot.command(name="prefix")
async def prefix_command(ctx: commands.Context) -> None:
    await ctx.send(f"My current prefix is `{bot.command_prefix}`")


@bot.command(name="set-prefix")
async def set_prefix_command(
    ctx: commands.Context,
    prefix: str,
) -> None:
    if ctx.author.id != ADMIN_ID:
        await ctx.send("❌ Only the configured bot admin can change the prefix.")
        return

    if not prefix or len(prefix) > 5 or any(char.isspace() for char in prefix):
        await ctx.send("❌ Prefix must be 1–5 characters and contain no spaces.")
        return

    bot.command_prefix = prefix

    await ctx.send(
        f"✅ Prefix changed to `{prefix}` for this bot session.\n"
        "To keep it after restarting, update `BOT_PREFIX` in your `.env` file."
    )


@bot.event
async def on_command_error(
    ctx: commands.Context,
    error: commands.CommandError,
) -> None:
    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            f"❌ Missing argument: `{error.param.name}`.\n"
            f"Use `{bot.command_prefix}help` to see command usage."
        )
        return

    if isinstance(error, commands.BadArgument):
        await ctx.send("❌ One or more arguments are invalid.")
        return

    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use this command.")
        return

    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(
            f"⏳ Please wait {error.retry_after:.1f} seconds before using this again."
        )
        return

    logger.exception(
        "Unhandled command error",
        exc_info=(type(error), error, error.__traceback__),
    )
    await ctx.send("❌ Something went wrong while running that command.")


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing from the environment.")

    logger.info("Starting %s...", BOT_NAME)
    bot.run(BOT_TOKEN, log_handler=None)


if __name__ == "__main__":
    main()
