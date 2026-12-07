
import discord
from discord.ext import commands

from bot import database
from bot.embeds import (
    create_embed,
    success_embed,
    error_embed,
    vps_list_embed,
    vps_info_embed,
)
from bot.permissions import (
    admin_only,
    is_admin,
    require_vps_access,
)


class UserCommands(commands.Cog):
    """HFX VPS MANAGER user commands."""

    def __init__(self, bot):
        self.bot = bot

    # ========================================================
    # MY VPS
    # ========================================================

    @commands.command(name="myvps")
    async def myvps(self, ctx):
        """List your VPS instances."""

        owned = database.get_user_vps(ctx.author.id)
        shared = database.get_shared_vps(ctx.author.id)

        embed = vps_list_embed(owned)

        if shared:
            embed.add_field(
                name="🔗 Shared VPS",
                value="\n".join(
                    f"`{vps['id']}` — {vps['display_name']}"
                    for vps in shared[:10]
                ),
                inline=False,
            )

        await ctx.send(embed=embed)

    # ========================================================
    # MANAGE VPS
    # ========================================================

    @commands.command(name="manage")
    async def manage(self, ctx, member: discord.Member = None):
        """
        Show VPS instances.

        $manage
        $manage @user (Admin only)
        """

        if member is not None and not is_admin(ctx.author.id):
            await ctx.send(
                embed=error_embed(
                    "Admin Only",
                    "You can only view your own VPS."
                )
            )
            return

        target = member or ctx.author
        vps_list = database.get_user_vps(target.id)

        embed = vps_list_embed(vps_list)
        embed.title = f"🖥️ VPS Management — {target.display_name}"

        if not vps_list:
            embed.description = "This user does not have any VPS instances."

        await ctx.send(embed=embed)

    # ========================================================
    # SHARE VPS ACCESS
    # ========================================================

    @commands.command(name="share-user")
    async def share_user(
        self,
        ctx,
        member: discord.Member,
        vps_id: int,
    ):
        """Share your VPS with another Discord user."""

        vps = database.get_vps(vps_id)

        if not vps:
            await ctx.send(
                embed=error_embed(
                    "VPS Not Found",
                    f"No VPS exists with ID `{vps_id}`."
                )
            )
            return

        if vps["owner_id"] != ctx.author.id:
            await ctx.send(
                embed=error_embed(
                    "Access Denied",
                    "Only the VPS owner can share access."
                )
            )
            return

        if member.bot:
            await ctx.send(
                embed=error_embed(
                    "Invalid User",
                    "You cannot share VPS access with a bot."
                )
            )
            return

        if member.id == ctx.author.id:
            await ctx.send(
                embed=error_embed(
                    "Invalid User",
                    "You already own this VPS."
                )
            )
            return

        try:
            database.share_vps(
                vps_id=vps_id,
                owner_id=ctx.author.id,
                shared_user_id=member.id,
            )
        except Exception:
            await ctx.send(
                embed=error_embed(
                    "Sharing Failed",
                    "Could not share this VPS. Please try again."
                )
            )
            return

        await ctx.send(
            embed=success_embed(
                "VPS Access Shared",
                f"VPS `{vps_id}` has been shared with {member.mention}."
            )
        )

    # ========================================================
    # REVOKE SHARED ACCESS
    # ========================================================

    @commands.command(name="share-ruser")
    async def share_ruser(
        self,
        ctx,
        member: discord.Member,
        vps_id: int,
    ):
        """Revoke access to your VPS."""

        vps = database.get_vps(vps_id)

        if not vps:
            await ctx.send(
                embed=error_embed(
                    "VPS Not Found",
                    f"No VPS exists with ID `{vps_id}`."
                )
            )
            return

        if vps["owner_id"] != ctx.author.id:
            await ctx.send(
                embed=error_embed(
                    "Access Denied",
                    "Only the VPS owner can revoke access."
                )
            )
            return

        database.revoke_vps_access(
            vps_id=vps_id,
            shared_user_id=member.id,
        )

        await ctx.send(
            embed=success_embed(
                "VPS Access Revoked",
                f"Access to VPS `{vps_id}` has been revoked from "
                f"{member.mention}."
            )
        )

    # ========================================================
    # MANAGE SHARED VPS
    # ========================================================

    @commands.command(name="manage-shared")
    async def manage_shared(
        self,
        ctx,
        owner: discord.Member,
        vps_id: int,
    ):
        """View a VPS shared by its owner."""

        vps = database.get_vps(vps_id)

        if not vps:
            await ctx.send(
                embed=error_embed(
                    "VPS Not Found",
                    f"No VPS exists with ID `{vps_id}`."
                )
            )
            return

        if vps["owner_id"] != owner.id:
            await ctx.send(
                embed=error_embed(
                    "Invalid Owner",
                    "The provided user does not own this VPS."
                )
            )
            return

        if not await require_vps_access(ctx, vps_id):
            return

        await ctx.send(embed=vps_info_embed(vps))

    # ========================================================
    # VPS INFORMATION
    # ========================================================

    @commands.command(name="vpsinfo")
    async def vpsinfo(self, ctx, vps_id: int):
        """Show information about a VPS."""

        vps = database.get_vps(vps_id)

        if not vps:
            await ctx.send(
                embed=error_embed(
                    "VPS Not Found",
                    f"No VPS exists with ID `{vps_id}`."
                )
            )
            return

        if not await require_vps_access(ctx, vps_id):
            return

        await ctx.send(embed=vps_info_embed(vps))


async def setup(bot):
    await bot.add_cog(UserCommands(bot))
