import asyncio
import re

from discord.ext import commands

from bot import database
from bot.embeds import error_embed, info_embed, success_embed
from bot.permissions import require_vps_access, register_user
from lxc import manager


SNAPSHOT_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,39}$")


class SnapshotCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _get_vps(self, ctx, vps_id: str):
        await register_user(ctx.author)

        vps = database.get_vps(vps_id)
        if not vps:
            await ctx.send(embed=error_embed(
                "VPS not found",
                f"No VPS found with ID `{vps_id}`."
            ))
            return None

        if not await require_vps_access(ctx, vps):
            return None

        return vps

    @commands.command(name="snapshot-create")
    async def snapshot_create(self, ctx, vps_id: str, name: str):
        """Create a snapshot of an accessible VPS."""
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        name = name.strip()
        if not SNAPSHOT_NAME_RE.fullmatch(name):
            await ctx.send(embed=error_embed(
                "Invalid snapshot name",
                "Name 1–40 characters ka ho: letters, numbers, `.`, `_`, `-`."
            ))
            return

        try:
            snapshot_name = await asyncio.to_thread(
                manager.create_snapshot, vps, name
            )
            database.add_snapshot(vps_id, snapshot_name)

            await ctx.send(embed=success_embed(
                "Snapshot Created",
                f"VPS: `{vps_id}`\nSnapshot: `{snapshot_name}`"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Snapshot creation failed", str(exc)))

    @commands.command(name="snapshot-list")
    async def snapshot_list(self, ctx, vps_id: str):
        """List snapshots for an accessible VPS."""
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        try:
            snapshots = await asyncio.to_thread(manager.list_snapshots, vps)
            if not snapshots:
                await ctx.send(embed=info_embed(
                    "VPS Snapshots",
                    f"VPS `{vps_id}` ke liye koi snapshot nahi mila."
                ))
                return

            lines = [f"• `{name}`" for name in snapshots[:25]]
            await ctx.send(embed=info_embed(
                f"VPS Snapshots — {vps_id}",
                "\n".join(lines)
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not list snapshots", str(exc)))

    @commands.command(name="snapshot-delete")
    async def snapshot_delete(self, ctx, vps_id: str, name: str):
        """Delete a snapshot from an accessible VPS."""
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        name = name.strip()
        if not SNAPSHOT_NAME_RE.fullmatch(name):
            await ctx.send(embed=error_embed(
                "Invalid snapshot name",
                "Snapshot name ka format invalid hai."
            ))
            return

        try:
            await asyncio.to_thread(manager.delete_snapshot, vps, name)
            database.delete_snapshot(vps_id, name)

            await ctx.send(embed=success_embed(
                "Snapshot Deleted",
                f"Snapshot `{name}` VPS `{vps_id}` se delete kar diya."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Snapshot deletion failed", str(exc)))


async def setup(bot):
    await bot.add_cog(SnapshotCommands(bot))
