import discord
from discord.ext import commands


HELP_CATEGORIES = {
    "User": {
        "description": "Account aur VPS access commands.",
        "commands": [
            "`$myvps` — Apne VPS dekho",
            "`$manage [@user]` — VPS management view; another user ke liye admin required",
            "`$share-user @user <vps_number>` — VPS access share karo",
            "`$share-ruser @user <vps_number>` — Shared access revoke karo",
            "`$manage-shared @owner <vps_number>` — Shared VPS manage karo",
            "`$invite` — Invite link dekho",
            "`$invite-stats` — Invite statistics dekho",
            "`$claim` — Available claim redeem karo",
        ],
    },
    "VPS": {
        "description": "VPS status, diagnostics aur lifecycle commands.",
        "commands": [
            "`$vpsinfo [vps-id]` — VPS details",
            "`$vps-stats <vps-id>` — Resource statistics",
            "`$vps-uptime <vps-id>` — Uptime",
            "`$vps-processes <vps-id>` — Process summary",
            "`$vps-logs <vps-id> [lines]` — Recent logs",
            "`$restart-vps <vps-id>` — VPS restart",
            "`$clone-vps <vps-id> [new_name]` — VPS clone",
            "`$vps-password <vps-id>` — Password operation",
            "`$vps-network <vps-id>` — Network information",
            "`$status <vps-id>` — VPS state",
            "`$snapshot-create <vps-id> <name>` — Snapshot create",
            "`$snapshot-list <vps-id>` — Snapshots list",
            "`$snapshot-delete <vps-id> <name>` — Snapshot delete",
            "`$virtualization <vps-id>` — Virtualization details",
            "`$neofetch <vps-id>` — System summary",
            "`$health <vps-id>` — Health check",
            "`$metrics <vps-id>` — Metrics",
            "`$rotate-password <vps-id>` — Password rotate",
        ],
    },
    "Ports": {
        "description": "Port forwarding aur user port allowances.",
        "commands": [
            "`$ports` — Port forwarding help/list",
            "`$ports add <vps_num> <port>` — Port add",
            "`$ports list` — Port list",
            "`$ports remove <id>` — Port remove",
            "`$ports-add-user <amount> @user` — User port allowance add",
            "`$ports-remove-user <amount> @user` — User port allowance remove",
            "`$ports-revoke <id>` — Port grant revoke",
        ],
    },
    "System": {
        "description": "Host resources aur system settings.",
        "commands": [
            "`$serverstats` — Host statistics",
            "`$resource-check` — Resource availability",
            "`$cpu-monitor <status|enable|disable>` — CPU monitor",
            "`$thresholds` — Current thresholds",
            "`$set-threshold <cpu> <ram>` — Thresholds set (admin)",
            "`$set-status <type> <name>` — Status display set (admin)",
            "`$os-list` — Available OS images",
        ],
    },
    "Bot": {
        "description": "Bot settings aur general commands.",
        "commands": [
            "`$ping` — Bot latency",
            "`$uptime` — Bot uptime",
            "`$prefix` — Current prefix",
            "`$set-prefix <prefix>` — Prefix change (admin)",
            "`$ai <problem>` — Ask the configured AI helper",
            "`$help` — Open this help menu",
        ],
    },
}


class HelpCategorySelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label=category,
                description=data["description"][:100],
                value=category,
                emoji=emoji,
            )
            for category, data, emoji in [
                ("User", HELP_CATEGORIES["User"], "👤"),
                ("VPS", HELP_CATEGORIES["VPS"], "🖥️"),
                ("Ports", HELP_CATEGORIES["Ports"], "🔌"),
                ("System", HELP_CATEGORIES["System"], "⚙️"),
                ("Bot", HELP_CATEGORIES["Bot"], "🤖"),
            ]
        ]

        super().__init__(
            placeholder="Help category select karo…",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="hfx_help_category",
        )

    async def callback(self, interaction: discord.Interaction):
        category = self.values[0]
        data = HELP_CATEGORIES[category]

        embed = discord.Embed(
            title=f"📚 HFX VPS MANAGER — {category}",
            description=data["description"],
            color=discord.Color.blurple(),
        )

        embed.add_field(
            name="Commands",
            value="\n".join(data["commands"]),
            inline=False,
        )
        embed.set_footer(text="Use the dropdown to switch categories.")

        await interaction.response.edit_message(embed=embed, view=self.view)


class HelpView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.add_item(HelpCategorySelect())


class HelpCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_command(self, ctx):
        embed = discord.Embed(
            title="📚 HFX VPS MANAGER — Help",
            description=(
                "Dropdown se category select karo.\n"
                "Commands ka access tumhare permissions aur VPS sharing "
                "settings par depend karta hai."
            ),
            color=discord.Color.blurple(),
        )

        embed.add_field(
            name="Available Categories",
            value="👤 User • 🖥️ VPS • 🔌 Ports • ⚙️ System • 🤖 Bot",
            inline=False,
        )

        await ctx.send(embed=embed, view=HelpView())


async def setup(bot):
    await bot.add_cog(HelpCommands(bot))
