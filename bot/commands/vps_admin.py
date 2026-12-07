import asyncio
import re

import discord
from discord.ext import commands

from bot import database
from bot.embeds import error_embed, success_embed
from bot.permissions import is_admin
from lxc import manager


VPS_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,39}$")


class VPSAdminCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _admin_check(self, ctx):
        if await is_admin(ctx.author):
            return True

        await ctx.send(embed=error_embed(
            "Permission denied",
            "Yeh command sirf admin use kar sakta hai."
        ))
        return False

    @commands.command(name="create-vps")
    @commands.guild_only()
    async def create_vps(self, ctx, member: discord.Member, name: str):
        """Create a VPS for a Discord member. Admin only."""
        if not await self._admin_check(ctx):
            return

        name = name.strip().lower()
        if not VPS_NAME_RE.fullmatch(name):
            await ctx.send(embed=error_embed(
                "Invalid VPS name",
                "Name 1–40 characters ka ho: letters, numbers, `.`, `_`, `-`."
            ))
            return

        try:
            # Implemented by the host-side LXC manager in a later file.
            container_name = await asyncio.to_thread(
                manager.create,
                name=name,
            )

            # Database registration must use the project's final add_vps
            # signature. Keep this guarded until that signature is aligned.
            database.add_vps(
                owner_id=member.id,
                container_name=container_name,
            )

            await ctx.send(embed=success_embed(
                "VPS Created",
                f"Owner: {member.mention}\nVPS: `{container_name}`"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("VPS creation failed", str(exc)))

    @commands.command(name="delete-vps")
    @commands.guild_only()
    async def delete_vps(self, ctx, vps_id: str):
        """Delete a VPS. Admin only; this is destructive."""
        if not await self._admin_check(ctx):
            return

        vps = database.get_vps(vps_id)
        if not vps:
            await ctx.send(embed=error_embed(
                "VPS not found",
                f"No VPS found with ID `{vps_id}`."
            ))
            return

        confirm = discord.ui.View(timeout=60)
        confirm.add_item(
            discord.ui.Button(
                label="Confirm delete",
                style=discord.ButtonStyle.danger,
                custom_id=f"hfx_delete_vps:{vps_id}",
            )
        )

        await ctx.send(
            embed=error_embed(
                "Confirm VPS deletion",
                f"Admin action: permanently delete VPS `{vps_id}`?\n"
                "This may remove its container data."
            ),
            view=confirm,
        )

    @commands.command(name="start-vps")
    @commands.guild_only()
    async def start_vps(self, ctx, vps_id: str):
        """Start a VPS. Admin only."""
        if not await self._admin_check(ctx):
            return

        vps = database.get_vps(vps_id)
        if not vps:
            await ctx.send(embed=error_embed(
                "VPS not found",
                f"No VPS found with ID `{vps_id}`."
            ))
            return

        try:
            await asyncio.to_thread(manager.start, vps)
            await ctx.send(embed=success_embed(
                "VPS Started",
                f"Start request sent for VPS `{vps_id}`."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("VPS start failed", str(exc)))

    @commands.command(name="stop-vps")
    @commands.guild_only()
    async def stop_vps(self, ctx, vps_id: str):
        """Stop a VPS. Admin only."""
        if not await self._admin_check(ctx):
            return

        vps = database.get_vps(vps_id)
        if not vps:
            await ctx.send(embed=error_embed(
                "VPS not found",
                f"No VPS found with ID `{vps_id}`."
            ))
            return

        try:
            await asyncio.to_thread(manager.stop, vps)
            await ctx.send(embed=success_embed(
                "VPS Stopped",
                f"Stop request sent for VPS `{vps_id}`."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("VPS stop failed", str(exc)))


async def setup(bot):
    await bot.add_cog(VPSAdminCommands(bot))
