import asyncio

from discord.ext import commands

from bot import database
from bot.embeds import error_embed, info_embed
from bot.permissions import require_vps_access, register_user
from lxc import manager


class VPSDiagnostics(commands.Cog):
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

    async def _send_result(self, ctx, title: str, vps, operation):
        try:
            result = await asyncio.to_thread(operation, vps)
            output = str(result).strip() or "No information available."

            if len(output) > 3800:
                output = output[:3800] + "\n…output truncated"

            await ctx.send(embed=info_embed(
                title,
                f"```text\n{output}\n```"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed(
                f"{title} failed",
                str(exc)
            ))

    @commands.command(name="vps-network")
    async def vps_network(self, ctx, vps_id: str):
        """Show network information for an accessible VPS."""
        vps = await self._get_vps(ctx, vps_id)
        if vps:
            await self._send_result(
                ctx, f"VPS Network — {vps_id}", vps, manager.get_network
            )

    @commands.command(name="virtualization")
    async def virtualization(self, ctx, vps_id: str):
        """Show virtualization/container details."""
        vps = await self._get_vps(ctx, vps_id)
        if vps:
            await self._send_result(
                ctx, f"Virtualization — {vps_id}", vps,
                manager.get_virtualization
            )

    @commands.command(name="neofetch")
    async def neofetch(self, ctx, vps_id: str):
        """Show a neofetch-style system summary."""
        vps = await self._get_vps(ctx, vps_id)
        if vps:
            await self._send_result(
                ctx, f"HFX System Summary — {vps_id}", vps,
                manager.get_neofetch
            )

    @commands.command(name="health")
    async def health(self, ctx, vps_id: str):
        """Run a read-only VPS health check."""
        vps = await self._get_vps(ctx, vps_id)
        if vps:
            await self._send_result(
                ctx, f"VPS Health — {vps_id}", vps, manager.get_health
            )

    @commands.command(name="metrics")
    async def metrics(self, ctx, vps_id: str):
        """Show VPS metrics."""
        vps = await self._get_vps(ctx, vps_id)
        if vps:
            await self._send_result(
                ctx, f"VPS Metrics — {vps_id}", vps, manager.get_metrics
            )


async def setup(bot):
    await bot.add_cog(VPSDiagnostics(bot))
