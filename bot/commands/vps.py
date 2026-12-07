import asyncio
import discord
from discord.ext import commands

from bot import database
from bot.embeds import success_embed, error_embed, info_embed
from bot.permissions import require_vps_access, register_user
from lxc import manager


class VPSCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _get_accessible_vps(self, ctx, vps_id: str):
        """Fetch VPS and verify the caller can manage it."""
        await register_user(ctx.author)

        vps = database.get_vps(vps_id)
        if not vps:
            await ctx.send(embed=error_embed("VPS not found", f"No VPS found with ID `{vps_id}`."))
            return None

        if not await require_vps_access(ctx, vps):
            return None

        return vps

    @commands.command(name="status")
    async def vps_status(self, ctx, vps_id: str):
        """Show the current state of a VPS."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        try:
            state = await asyncio.to_thread(manager.get_status, vps)
            await ctx.send(embed=info_embed(
                "VPS Status",
                f"VPS: `{vps_id}`\nStatus: **{state}**"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Status check failed", str(exc)))

    @commands.command(name="vps-stats")
    async def vps_stats(self, ctx, vps_id: str):
        """Show CPU, memory and disk statistics."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        try:
            stats = await asyncio.to_thread(manager.get_stats, vps)
            embed = info_embed("VPS Resource Statistics", f"VPS: `{vps_id}`")

            for label, value in stats.items():
                embed.add_field(name=str(label), value=str(value), inline=True)

            await ctx.send(embed=embed)
        except Exception as exc:
            await ctx.send(embed=error_embed("Stats unavailable", str(exc)))

    @commands.command(name="vps-uptime")
    async def vps_uptime(self, ctx, vps_id: str):
        """Show VPS uptime."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        try:
            uptime = await asyncio.to_thread(manager.get_uptime, vps)
            await ctx.send(embed=info_embed(
                "VPS Uptime",
                f"VPS: `{vps_id}`\nUptime: **{uptime}**"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Uptime unavailable", str(exc)))

    @commands.command(name="vps-processes")
    async def vps_processes(self, ctx, vps_id: str):
        """Show a safe, read-only process summary."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        try:
            processes = await asyncio.to_thread(manager.get_processes, vps)
            output = str(processes).strip() or "No process information returned."

            if len(output) > 3800:
                output = output[:3800] + "\n…output truncated"

            await ctx.send(embed=info_embed(
                "VPS Processes",
                f"```text\n{output}\n```"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not fetch processes", str(exc)))

    @commands.command(name="vps-logs")
    async def vps_logs(self, ctx, vps_id: str, lines: int = 30):
        """Show recent VPS logs. Allowed range: 1–100 lines."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        if not 1 <= lines <= 100:
            await ctx.send(embed=error_embed(
                "Invalid line count",
                "Choose between `1` and `100` lines."
            ))
            return

        try:
            logs = await asyncio.to_thread(manager.get_logs, vps, lines)
            output = str(logs).strip() or "No logs available."

            if len(output) > 3800:
                output = output[-3800:]

            await ctx.send(embed=info_embed(
                f"Recent VPS Logs ({lines} lines)",
                f"```text\n{output}\n```"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not fetch logs", str(exc)))

    @commands.command(name="restart-vps")
    async def restart_vps(self, ctx, vps_id: str):
        """Restart a VPS the caller is allowed to manage."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        try:
            await asyncio.to_thread(manager.restart, vps)
            await ctx.send(embed=success_embed(
                "VPS Restart Requested",
                f"Restart request sent for VPS `{vps_id}`."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Restart failed", str(exc)))

    @commands.command(name="clone-vps")
    async def clone_vps(self, ctx, vps_id: str, *, new_name: str = None):
        """Clone an accessible VPS with a validated name."""
        vps = await self._get_accessible_vps(ctx, vps_id)
        if not vps:
            return

        if new_name:
            new_name = new_name.strip()

        try:
            result = await asyncio.to_thread(manager.clone, vps, new_name)
            await ctx.send(embed=success_embed(
                "VPS Clone Created",
                f"Source VPS: `{vps_id}`\nNew VPS: `{result}`"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Clone failed", str(exc)))


async def setup(bot):
    await bot.add_cog(VPSCommands(bot))
