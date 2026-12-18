# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""Feedback - members send feedback that is posted in a dedicated channel."""
from __future__ import annotations

import discord
from discord import ui
from discord.ext import commands

from utils import hx_store as store

NS = "feedback"
ACCENT = discord.Colour(0x010101)


def _v2_card(title: str, body: str, thumb: str | None = None, footer: str | None = None) -> ui.LayoutView:
    view = ui.LayoutView(timeout=None)
    container = ui.Container(accent_color=ACCENT)
    if thumb:
        section = ui.Section(
            ui.TextDisplay(f"### {title}\n{body}"),
            accessory=ui.Thumbnail(media=thumb),
        )
        container.add_item(section)
    else:
        container.add_item(ui.TextDisplay(f"### {title}"))
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(body))
    if footer:
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(f"-# {footer}"))
    view.add_item(container)
    return view


class Feedback(commands.Cog, name="Feedback"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.group(name="feedback", invoke_without_command=True)
    @commands.guild_only()
    async def feedback(self, ctx: commands.Context):
        await ctx.send(view=_v2_card("Feedback", f"Send feedback with `{ctx.clean_prefix}feedback send <message>`."))

    @feedback.command(name="channel")
    @commands.has_permissions(manage_guild=True)
    async def fb_channel(self, ctx, channel: discord.TextChannel):
        await store.put(NS, ctx.guild.id, {"channel": channel.id})
        await ctx.send(view=_v2_card("Feedback", f"Feedback will be posted in {channel.mention}."))

    @feedback.command(name="send")
    @commands.cooldown(1, 30, commands.BucketType.user)
    async def fb_send(self, ctx, *, text: str):
        cfg = await store.get(NS, ctx.guild.id)
        ch = ctx.guild.get_channel(cfg["channel"]) if cfg else None
        if ch is None:
            return await ctx.send(view=_v2_card("Feedback", "Feedback is not set up here. An admin must run `feedback channel #channel`."))
        view = _v2_card(
            f"Feedback from {ctx.author}",
            text[:3500],
            thumb=ctx.author.display_avatar.url,
            footer=f"User ID: {ctx.author.id}",
        )
        msg = await ch.send(view=view, allowed_mentions=discord.AllowedMentions.none())
        for em in ("\U0001F44D", "\U0001F44E"):
            try:
                await msg.add_reaction(em)
            except discord.HTTPException:
                break
        await ctx.send(view=_v2_card("Feedback", "Thanks, your feedback was sent."))

    @feedback.command(name="disable")
    @commands.has_permissions(manage_guild=True)
    async def fb_disable(self, ctx):
        await store.delete(NS, ctx.guild.id)
        await ctx.send(view=_v2_card("Feedback", "Feedback disabled."))

    @feedback.command(name="config")
    @commands.has_permissions(manage_guild=True)
    async def fb_config(self, ctx):
        cfg = await store.get(NS, ctx.guild.id)
        msg = f"Feedback channel: <#{cfg['channel']}>" if cfg else "Feedback is not set up."
        await ctx.send(view=_v2_card("Feedback Config", msg))


async def setup(bot):
    await bot.add_cog(Feedback(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
