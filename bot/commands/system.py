import os
import platform
import shutil
import time

import discord
from discord.ext import commands

from bot.embeds import error_embed, info_embed, success_embed
from bot.permissions import is_admin


def _read_cpu_times():
    """Read aggregate CPU counters from /proc/stat."""
    try:
        with open("/proc/stat", "r", encoding="utf-8") as file:
            fields = file.readline().split()[1:]

        values = [int(value) for value in fields]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        total = sum(values)
        return idle, total
    except (OSError, ValueError, IndexError):
        return None


def _cpu_usage():
    """Estimate host CPU usage over a short sampling interval."""
    first = _read_cpu_times()
    if first is None:
        return "Unavailable"

    time.sleep(0.15)
    second = _read_cpu_times()
    if second is None:
        return "Unavailable"

    idle_delta = second[0] - first[0]
    total_delta = second[1] - first[1]

    if total_delta <= 0:
        return "Unavailable"

    percent = 100 * (1 - idle_delta / total_delta)
    return f"{max(0, min(100, percent)):.1f}%"


def _memory_info():
    """Return host memory totals from /proc/meminfo, in MiB."""
    values = {}

    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as file:
            for line in file:
                key, raw_value = line.split(":", 1)
                values[key] = int(raw_value.strip().split()[0])
    except (OSError, ValueError, IndexError):
        return None

    total = values.get("MemTotal")
    available = values.get("MemAvailable")

    if not total or available is None:
        return None

    used = total - available
    percent = 100 * used / total
    return used // 1024, total // 1024, percent


class SystemCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cpu_monitor_enabled = False
        self.cpu_threshold = 90
        self.ram_threshold = 90
        self.status_type = "playing"
        self.status_name = "HFX VPS MANAGER"

    @commands.command(name="serverstats")
    async def serverstats(self, ctx):
        """Show host CPU, memory, disk and platform details."""
        memory = _memory_info()
        disk = shutil.disk_usage("/")

        embed = discord.Embed(
            title="🖥️ Host Server Statistics",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="CPU Usage", value=_cpu_usage(), inline=True)
        embed.add_field(
            name="CPU Cores",
            value=str(os.cpu_count() or "Unknown"),
            inline=True,
        )
        embed.add_field(
            name="Memory",
            value=(
                f"{memory[0]} / {memory[1]} MiB ({memory[2]:.1f}%)"
                if memory else "Unavailable"
            ),
            inline=False,
        )
        embed.add_field(
            name="Disk",
            value=(
                f"{disk.used // (1024 ** 3)} / "
                f"{disk.total // (1024 ** 3)} GiB "
                f"({100 * disk.used / disk.total:.1f}%)"
            ),
            inline=False,
        )
        embed.add_field(
            name="Platform",
            value=f"{platform.system()} {platform.release()}",
            inline=False,
        )
        await ctx.send(embed=embed)

    @commands.command(name="resource-check")
    async def resource_check(self, ctx):
        """Check host resource availability."""
        memory = _memory_info()
        disk = shutil.disk_usage("/")

        lines = [
            f"CPU usage: **{_cpu_usage()}**",
            f"CPU cores: **{os.cpu_count() or 'Unknown'}**",
            (
                f"Memory available: **{memory[1] - memory[0]} MiB**"
                if memory else "Memory available: **Unavailable**"
            ),
            f"Disk available: **{disk.free // (1024 ** 3)} GiB**",
        ]

        await ctx.send(embed=info_embed("Resource Check", "\n".join(lines)))

    @commands.command(name="cpu-monitor")
    async def cpu_monitor(self, ctx, action: str = "status"):
        """Show or toggle the in-memory CPU monitor setting."""
        action = action.lower()

        if action == "status":
            state = "enabled" if self.cpu_monitor_enabled else "disabled"
            await ctx.send(embed=info_embed(
                "CPU Monitor",
                f"CPU monitor is currently **{state}**."
            ))
            return

        if action not in {"enable", "disable"}:
            await ctx.send(embed=error_embed(
                "Invalid option",
                "Use `$cpu-monitor status`, `enable`, or `disable`."
            ))
            return

        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        self.cpu_monitor_enabled = action == "enable"
        await ctx.send(embed=success_embed(
            "CPU Monitor Updated",
            f"CPU monitor **{action}** kar diya."
        ))

    @commands.command(name="thresholds")
    async def thresholds(self, ctx):
        """Show configured CPU and RAM alert thresholds."""
        await ctx.send(embed=info_embed(
            "Resource Thresholds",
            f"CPU threshold: **{self.cpu_threshold}%**\n"
            f"RAM threshold: **{self.ram_threshold}%**"
        ))

    @commands.command(name="set-threshold")
    async def set_threshold(self, ctx, cpu: int, ram: int):
        """Set CPU and RAM thresholds (admin only)."""
        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        if not 1 <= cpu <= 100 or not 1 <= ram <= 100:
            await ctx.send(embed=error_embed(
                "Invalid threshold",
                "CPU aur RAM thresholds `1–100` ke beech hone chahiye."
            ))
            return

        self.cpu_threshold = cpu
        self.ram_threshold = ram

        await ctx.send(embed=success_embed(
            "Thresholds Updated",
            f"CPU: **{cpu}%**\nRAM: **{ram}%**"
        ))

    @commands.command(name="set-status")
    async def set_status(self, ctx, status_type: str, *, name: str):
        """Update the bot presence text (admin only)."""
        if not await is_admin(ctx.author):
            await ctx.send(embed=error_embed(
                "Permission denied",
                "Yeh command sirf admin use kar sakta hai."
            ))
            return

        status_type = status_type.lower()
        allowed_types = {
            "playing": discord.ActivityType.playing,
            "watching": discord.ActivityType.watching,
            "listening": discord.ActivityType.listening,
            "competing": discord.ActivityType.competing,
        }

        if status_type not in allowed_types:
            await ctx.send(embed=error_embed(
                "Invalid status type",
                "Use `playing`, `watching`, `listening`, or `competing`."
            ))
            return

        name = name.strip()
        if not name or len(name) > 128:
            await ctx.send(embed=error_embed(
                "Invalid status name",
                "Status name 1–128 characters ka hona chahiye."
            ))
            return

        self.status_type = status_type
        self.status_name = name

        activity = discord.Activity(type=allowed_types[status_type], name=name)
        await self.bot.change_presence(activity=activity)

        await ctx.send(embed=success_embed(
            "Bot Status Updated",
            f"Type: **{status_type}**\nName: **{name}**"
        ))

    @commands.command(name="os-list")
    async def os_list(self, ctx):
        """Show OS templates currently configured for this project."""
        default_os = os.getenv("DEFAULT_OS", "ubuntu")
        default_release = os.getenv("DEFAULT_OS_RELEASE", "24.04")

        await ctx.send(embed=info_embed(
            "Available OS Templates",
            f"Configured default: **{default_os} {default_release}**\n\n"
            "Actual installable templates depend on the LXC host configuration."
        ))


async def setup(bot):
    await bot.add_cog(SystemCommands(bot))
