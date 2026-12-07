
import discord
from datetime import datetime, timezone


# ============================================================
# HFX VPS MANAGER EMBED THEME
# ============================================================

BRAND_NAME = "HFX VPS MANAGER"
BRAND_COLOR = 0x5865F2

SUCCESS_COLOR = 0x2ECC71
ERROR_COLOR = 0xE74C3C
WARNING_COLOR = 0xF1C40F
INFO_COLOR = 0x3498DB


def create_embed(
    title: str,
    description: str = "",
    color: int = BRAND_COLOR
) -> discord.Embed:
    """Create a branded HFX VPS MANAGER embed."""

    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.now(timezone.utc)
    )

    embed.set_footer(
        text=BRAND_NAME
    )

    return embed


# ============================================================
# SUCCESS / ERROR / WARNING EMBEDS
# ============================================================

def success_embed(
    title: str,
    description: str = ""
) -> discord.Embed:
    return create_embed(
        title=f"✅ {title}",
        description=description,
        color=SUCCESS_COLOR
    )


def error_embed(
    title: str,
    description: str = ""
) -> discord.Embed:
    return create_embed(
        title=f"❌ {title}",
        description=description,
        color=ERROR_COLOR
    )


def warning_embed(
    title: str,
    description: str = ""
) -> discord.Embed:
    return create_embed(
        title=f"⚠️ {title}",
        description=description,
        color=WARNING_COLOR
    )


def info_embed(
    title: str,
    description: str = ""
) -> discord.Embed:
    return create_embed(
        title=f"ℹ️ {title}",
        description=description,
        color=INFO_COLOR
    )


# ============================================================
# BOT STATUS EMBEDS
# ============================================================

def ping_embed(latency_ms: float) -> discord.Embed:
    embed = create_embed(
        "🏓 Bot Latency",
        "HFX VPS MANAGER is responding."
    )

    embed.add_field(
        name="Latency",
        value=f"`{latency_ms:.2f} ms`",
        inline=True
    )

    return embed


def uptime_embed(uptime: str) -> discord.Embed:
    embed = create_embed(
        "⏱️ Bot Uptime",
        "Current bot session uptime."
    )

    embed.add_field(
        name="Uptime",
        value=f"`{uptime}`",
        inline=False
    )

    return embed


# ============================================================
# VPS INFORMATION EMBEDS
# ============================================================

def vps_info_embed(vps) -> discord.Embed:
    """Create a VPS information embed from a database record."""

    status = str(vps["status"]).lower()

    status_display = {
        "running": "🟢 Running",
        "stopped": "🔴 Stopped",
        "starting": "🟡 Starting",
        "stopping": "🟡 Stopping",
        "error": "❌ Error"
    }.get(status, "⚪ Unknown")

    embed = create_embed(
        f"🖥️ VPS Information — {vps['display_name']}"
    )

    embed.add_field(
        name="VPS ID",
        value=f"`{vps['id']}`",
        inline=True
    )

    embed.add_field(
        name="Status",
        value=status_display,
        inline=True
    )

    embed.add_field(
        name="Operating System",
        value=f"{vps['os_name']} {vps['os_release']}",
        inline=True
    )

    embed.add_field(
        name="CPU",
        value=f"`{vps['cpu']} vCPU`",
        inline=True
    )

    embed.add_field(
        name="RAM",
        value=f"`{vps['ram_mb']} MB`",
        inline=True
    )

    embed.add_field(
        name="Disk",
        value=f"`{vps['disk_gb']} GB`",
        inline=True
    )

    embed.add_field(
        name="Container",
        value=f"`{vps['container_name']}`",
        inline=False
    )

    embed.add_field(
        name="IPv4",
        value=f"`{vps['ipv4'] or 'Not assigned'}`",
        inline=True
    )

    return embed


def vps_list_embed(vps_list) -> discord.Embed:
    """Create a list of VPS instances."""

    embed = create_embed(
        "🖥️ Your VPS Instances",
        "Here are your registered VPS instances."
    )

    if not vps_list:
        embed.description = "You do not have any VPS instances."
        return embed

    for vps in vps_list[:25]:
        status = str(vps["status"]).lower()

        status_icon = "🟢" if status == "running" else "🔴"

        embed.add_field(
            name=f"{status_icon} {vps['display_name']}",
            value=(
                f"**VPS ID:** `{vps['id']}`\n"
                f"**OS:** {vps['os_name']} {vps['os_release']}\n"
                f"**Resources:** {vps['cpu']} CPU / "
                f"{vps['ram_mb']} MB RAM / "
                f"{vps['disk_gb']} GB Disk"
            ),
            inline=False
        )

    if len(vps_list) > 25:
        embed.set_footer(
            text=f"{BRAND_NAME} • Showing first 25 of {len(vps_list)} VPS"
        )

    return embed


# ============================================================
# VPS RESOURCE EMBEDS
# ============================================================

def resource_embed(
    vps_name: str,
    cpu_usage: str,
    ram_usage: str,
    disk_usage: str
) -> discord.Embed:
    """Create a VPS resource usage embed."""

    embed = create_embed(
        f"📊 Resource Usage — {vps_name}"
    )

    embed.add_field(
        name="CPU Usage",
        value=f"`{cpu_usage}`",
        inline=True
    )

    embed.add_field(
        name="RAM Usage",
        value=f"`{ram_usage}`",
        inline=True
    )

    embed.add_field(
        name="Disk Usage",
        value=f"`{disk_usage}`",
        inline=True
    )

    return embed


# ============================================================
# COMMAND HELP EMBED
# ============================================================

def help_embed() -> discord.Embed:
    """Create the main command help embed."""

    embed = create_embed(
        "📚 HFX VPS MANAGER — Command Help",
        (
            "Use the dropdown menu below to switch categories.\n\n"
            "💡 **Tip:** Use `$myvps` to see your VPS and "
            "`$manage` to control them."
        )
    )

    embed.add_field(
        name="👤 User Commands",
        value=(
            "`$ping` — Check bot latency\n"
            "`$uptime` — Show host uptime\n"
            "`$myvps` — List your VPS\n"
            "`$manage [@user]` — Manage VPS (Admin only)\n"
            "`$share-user @user <vps_number>` — Share VPS\n"
            "`$share-ruser @user <vps_number>` — Revoke access\n"
            "`$manage-shared @owner <vps_number>` — Manage shared VPS\n"
            "`$invite` — Create personal invite link\n"
            "`$invite-stats` — Show invite rewards\n"
            "`$claim` — Claim unlocked VPS reward"
        ),
        inline=False
    )

    embed.add_field(
        name="🖥️ VPS Management",
        value=(
            "`$vpsinfo <id>` — VPS information\n"
            "`$vps-stats <id>` — Resource stats\n"
            "`$vps-uptime <id>` — VPS uptime\n"
            "`$vps-processes <id>` — Running processes\n"
            "`$vps-logs <id> [lines]` — VPS logs\n"
            "`$restart-vps <id>` — Restart VPS\n"
            "`$clone-vps <id> [new_name]` — Clone VPS\n"
            "`$vps-password <id>` — Reset root password\n"
            "`$vps-network <id>` — Network configuration\n"
            "`$status <id>` — VPS status\n"
            "`$snapshot-create <id> [name]` — Create snapshot\n"
            "`$snapshot-list <id>` — List snapshots\n"
            "`$snapshot-delete <id> <name>` — Delete snapshot\n"
            "`$vps-virtualization <id>` — Virtualization details\n"
            "`$vps-neofetch <id>` — Guest system information\n"
            "`$vps-health <id>` — VPS health check\n"
            "`$vps-metrics <id>` — Live VPS metrics\n"
            "`$vps-rotate-password <id>` — Rotate root password"
        ),
        inline=False
    )

    embed.add_field(
        name="🔌 Port Forwarding",
        value=(
            "`$ports [add <vps_num> <port> | list | remove <id>]`\n"
            "`$ports-add-user <amount> @user` — Admin only\n"
            "`$ports-remove-user <amount> @user` — Admin only\n"
            "`$ports-revoke <id>` — Admin only"
        ),
        inline=False
    )

    embed.add_field(
        name="⚙️ System Commands",
        value=(
            "`$serverstats` — Server statistics\n"
            "`$resource-check` — High usage VPS check\n"
            "`$cpu-monitor <status|enable|disable>`\n"
            "`$thresholds` — Resource thresholds\n"
            "`$set-threshold <cpu> <ram>` — Admin only\n"
            "`$set-status <type> <name>` — Admin only\n"
            "`$os-list` — Available OS images"
        ),
        inline=False
    )

    embed.add_field(
        name="🤖 Bot Control",
        value=(
            "`$help` — Show this help menu\n"
            "`$prefix` — Show current prefix\n"
            "`$set-prefix <prefix>` — Admin only\n"
            "`$ai <problem>` — AI diagnosis guidance"
        ),
        inline=False
    )

    return embed
