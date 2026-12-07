from discord.ext import commands

from bot import database
from bot.config import PANEL_URL
from bot.embeds import error_embed, info_embed
from bot.permissions import require_vps_access, register_user


class VPSSecurityCommands(commands.Cog):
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

    @commands.command(name="vps-password")
    async def vps_password(self, ctx, vps_id: str):
        """Show the secure password-management route for a VPS."""
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        await ctx.send(embed=info_embed(
            "VPS Password",
            f"VPS: `{vps_id}`\n"
            "Password ko Discord par send nahi kiya jayega.\n\n"
            f"Secure panel par login karke password manage karo: {PANEL_URL}"
        ))

    @commands.command(name="rotate-password")
    async def rotate_password(self, ctx, vps_id: str):
        """Direct the authorized VPS user to the secure password-rotation flow."""
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        await ctx.send(embed=info_embed(
            "Password Rotation",
            f"VPS: `{vps_id}`\n"
            "Password rotation abhi panel ke secure flow se karni hai. "
            "Naya password Discord chat mein share nahi hoga.\n\n"
            f"Panel: {PANEL_URL}"
        ))


async def setup(bot):
    await bot.add_cog(VPSSecurityCommands(bot))
