import discord
from discord.ext import commands

from bot import database
from bot.embeds import success_embed, error_embed, info_embed
from bot.permissions import is_admin, require_vps_access, register_user


class PortCommands(commands.Cog):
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

    @commands.group(name="ports", invoke_without_command=True)
    async def ports(self, ctx):
        embed = info_embed(
            "Port Forwarding",
            "Use the subcommands below:\n"
            "`$ports add <vps-id> <port>`\n"
            "`$ports list <vps-id>`\n"
            "`$ports remove <forward-id>`"
        )
        await ctx.send(embed=embed)

    @ports.command(name="add")
    async def ports_add(self, ctx, vps_id: str, port: int):
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        if not 1 <= port <= 65535:
            await ctx.send(embed=error_embed(
                "Invalid port",
                "Port number `1–65535` ke beech hona chahiye."
            ))
            return

        try:
            # Database helper records the request. Firewall/NAT application
            # is handled by the host-side networking backend.
            forward_id = database.add_port_forward(
                vps_id=vps_id,
                user_id=ctx.author.id,
                port=port,
            )
            await ctx.send(embed=success_embed(
                "Port Forward Added",
                f"VPS: `{vps_id}`\nPort: `{port}`\nForward ID: `{forward_id}`"
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not add port", str(exc)))

    @ports.command(name="list")
    async def ports_list(self, ctx, vps_id: str):
        vps = await self._get_vps(ctx, vps_id)
        if not vps:
            return

        try:
            forwards = database.list_port_forwards(vps_id=vps_id)

            if not forwards:
                await ctx.send(embed=info_embed(
                    "Port Forwards",
                    f"VPS `{vps_id}` ke liye koi port forward nahi hai."
                ))
                return

            lines = []
            for item in forwards[:25]:
                forward_id = item["id"]
                port = item["port"]
                lines.append(f"`{forward_id}` — port `{port}`")

            await ctx.send(embed=info_embed(
                f"Port Forwards — {vps_id}",
                "\n".join(lines)
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not list ports", str(exc)))

    @ports.command(name="remove")
    async def ports_remove(self, ctx, forward_id: int):
        try:
            forward = database.get_port_forward(forward_id)
            if not forward:
                await ctx.send(embed=error_embed(
                    "Forward not found",
                    f"No port forward found with ID `{forward_id}`."
                ))
                return

            vps_id = str(forward["vps_id"])
            vps = await self._get_vps(ctx, vps_id)
            if not vps:
                return

            removed = database.delete_port_forward(forward_id)
            if not removed:
                await ctx.send(embed=error_embed(
                    "Remove failed",
                    "Port forward database se remove nahi hua."
                ))
                return

            await ctx.send(embed=success_embed(
                "Port Forward Removed",
                f"Forward `{forward_id}` remove kar diya."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not remove port", str(exc)))

    @commands.command(name="ports-add-user")
    @commands.guild_only()
    async def ports_add_user(self, ctx, amount: int, member: discord.Member):
        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        if not 1 <= amount <= 100:
            await ctx.send(embed=error_embed(
                "Invalid amount",
                "Amount `1–100` ke beech hona chahiye."
            ))
            return

        try:
            database.add_user_port_allowance(member.id, amount)
            await ctx.send(embed=success_embed(
                "Port Allowance Updated",
                f"{member.mention} ko `{amount}` additional port(s) diye."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Allowance update failed", str(exc)))

    @commands.command(name="ports-remove-user")
    @commands.guild_only()
    async def ports_remove_user(self, ctx, amount: int, member: discord.Member):
        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        if not 1 <= amount <= 100:
            await ctx.send(embed=error_embed(
                "Invalid amount",
                "Amount `1–100` ke beech hona chahiye."
            ))
            return

        try:
            database.remove_user_port_allowance(member.id, amount)
            await ctx.send(embed=success_embed(
                "Port Allowance Updated",
                f"{member.mention} se `{amount}` port allowance remove ki."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Allowance update failed", str(exc)))

    @commands.command(name="ports-revoke")
    @commands.guild_only()
    async def ports_revoke(self, ctx, forward_id: int):
        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        try:
            removed = database.delete_port_forward(forward_id)
            if not removed:
                await ctx.send(embed=error_embed(
                    "Forward not found",
                    f"Forward `{forward_id}` nahi mila."
                ))
                return

            await ctx.send(embed=success_embed(
                "Port Forward Revoked",
                f"Admin ne forward `{forward_id}` revoke kar diya."
            ))
        except Exception as exc:
            await ctx.send(embed=error_embed("Revoke failed", str(exc)))


async def setup(bot):
    await bot.add_cog(PortCommands(bot))
