
import discord
from discord.ext import commands

from bot import database
from bot.config import ADMIN_ID, BOT_PREFIX


# ============================================================
# ADMIN CHECKS
# ============================================================

def is_main_admin(user_id: int) -> bool:
    """Check whether the user is the configured main admin."""

    return user_id == ADMIN_ID


def is_admin(user_id: int) -> bool:
    """Check whether the user is an admin."""

    return is_main_admin(user_id) or database.is_admin(user_id)


def admin_only():
    """Discord command check for admin-only commands."""

    async def predicate(ctx: commands.Context):
        if is_admin(ctx.author.id):
            return True

        raise commands.CheckFailure(
            "You must be an administrator to use this command."
        )

    return commands.check(predicate)


# ============================================================
# VPS ACCESS CHECKS
# ============================================================

def can_manage_vps(user_id: int, vps_id: int) -> bool:
    """Check whether a user can manage a VPS."""

    if is_admin(user_id):
        return True

    return database.can_manage_vps(user_id, vps_id)


async def require_vps_access(
    ctx: commands.Context,
    vps_id: int
) -> bool:
    """Check VPS access and send an error if access is denied."""

    if can_manage_vps(ctx.author.id, vps_id):
        return True

    embed = discord.Embed(
        title="Access Denied",
        description=(
            "You do not have permission to manage this VPS.\n\n"
            "You can manage your own VPS or a VPS shared with you."
        ),
        color=discord.Color.red()
    )

    await ctx.send(embed=embed)
    return False


# ============================================================
# COMMAND ERROR HANDLING
# ============================================================

async def send_permission_error(
    ctx: commands.Context,
    error: commands.CommandError
):
    """Send a user-friendly permission error."""

    if isinstance(error, commands.CheckFailure):
        embed = discord.Embed(
            title="Permission Denied",
            description=str(error) or (
                "You do not have permission to use this command."
            ),
            color=discord.Color.red()
        )

        await ctx.send(embed=embed)


# ============================================================
# USER REGISTRATION
# ============================================================

async def register_user(user: discord.abc.User):
    """Register a Discord user in the database."""

    database.add_user(
        discord_id=user.id,
        username=str(user),
        is_admin=is_main_admin(user.id)
    )


# ============================================================
# ADMIN DECORATOR ALIAS
# ============================================================

def owner_only():
    """Alias for admin_only."""

    return admin_only()
