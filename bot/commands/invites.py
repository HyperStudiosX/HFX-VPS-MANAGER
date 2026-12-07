import discord
from discord.ext import commands

from bot import database
from bot.embeds import error_embed, info_embed, success_embed
from bot.permissions import register_user


class InviteCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="invite")
    @commands.guild_only()
    async def invite(self, ctx):
        """Create an invite link for the current Discord server."""
        if not ctx.channel.permissions_for(ctx.guild.me).create_instant_invite:
            await ctx.send(embed=error_embed(
                "Missing permission",
                "Bot ko is channel mein **Create Invite** permission chahiye."
            ))
            return

        try:
            invite = await ctx.channel.create_invite(
                max_age=86400,
                max_uses=0,
                unique=True,
                reason=f"Invite requested by Discord user {ctx.author.id}",
            )
            await ctx.send(embed=success_embed(
                "Server Invite",
                f"Invite link: {invite.url}\nExpires in: **24 hours**"
            ))
        except discord.Forbidden:
            await ctx.send(embed=error_embed(
                "Invite creation failed",
                "Bot ke paas invite create karne ki permission nahi hai."
            ))
        except discord.HTTPException as exc:
            await ctx.send(embed=error_embed("Invite creation failed", str(exc)))

    @commands.command(name="invite-stats")
    async def invite_stats(self, ctx):
        """Show invite/referral statistics for the caller."""
        await register_user(ctx.author)

        try:
            stats = database.get_invite_stats(ctx.author.id)
        except AttributeError:
            await ctx.send(embed=error_embed(
                "Invite tracking unavailable",
                "`database.get_invite_stats()` abhi implement nahi hai."
            ))
            return
        except Exception as exc:
            await ctx.send(embed=error_embed("Could not fetch invite stats", str(exc)))
            return

        if not stats:
            stats = {}

        total = stats.get("total", 0)
        claimed = stats.get("claimed", 0)
        pending = stats.get("pending", 0)

        await ctx.send(embed=info_embed(
            "Invite Statistics",
            f"Invites: **{total}**\n"
            f"Claimed: **{claimed}**\n"
            f"Pending: **{pending}**"
        ))

    @commands.command(name="claim")
    async def claim(self, ctx):
        """Claim an available invite reward."""
        await register_user(ctx.author)

        try:
            result = database.claim_invite_reward(ctx.author.id)
        except AttributeError:
            await ctx.send(embed=error_embed(
                "Claim system unavailable",
                "`database.claim_invite_reward()` abhi implement nahi hai."
            ))
            return
        except Exception as exc:
            await ctx.send(embed=error_embed("Claim failed", str(exc)))
            return

        if not result:
            await ctx.send(embed=error_embed(
                "Nothing to claim",
                "Abhi tumhare account par koi available claim nahi hai."
            ))
            return

        await ctx.send(embed=success_embed(
            "Claim Successful",
            f"Claim complete. Reward: **{result}**"
        ))


async def setup(bot):
    await bot.add_cog(InviteCommands(bot))
