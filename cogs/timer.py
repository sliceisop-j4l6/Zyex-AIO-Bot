# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

import asyncio
import discord
from discord import ui
from discord.ext import commands


ACCENT = discord.Colour(0x010101)


def blacklist_check():
    return commands.check(lambda ctx: True)


def ignore_check():
    return commands.check(lambda ctx: True)


def _format_remaining(seconds: int) -> str:
    if seconds <= 0:
        return "Time is up!"
    if seconds >= 3600:
        return f"**{seconds // 3600}** hours, **{(seconds % 3600) // 60}** minutes, **{seconds % 60}** seconds"
    if seconds >= 60:
        return f"**{seconds // 60}** minutes, **{seconds % 60}** seconds"
    return f"**{seconds}** seconds"


def _timer_view(title: str, body: str, footer: str) -> ui.LayoutView:
    view = ui.LayoutView(timeout=None)
    container = ui.Container(accent_color=ACCENT)
    container.add_item(ui.TextDisplay(f"### {title}"))
    container.add_item(ui.Separator(visible=True))
    container.add_item(ui.TextDisplay(body))
    container.add_item(ui.Separator(visible=True))
    container.add_item(ui.TextDisplay(f"-# {footer}"))
    view.add_item(container)
    return view


class Timer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="timer", aliases=["tstart"], description="Starts a timer")
    @blacklist_check()
    @ignore_check()
    @commands.cooldown(1, 30, commands.BucketType.user)
    async def _timer(self, ctx, times: str, *, title: str = None):
        if title is None:
            title = "Timer"

        try:
            try:
                remaining = int(times)
            except ValueError:
                convert_map = {"s": 1, "m": 60, "h": 3600, "d": 86400}
                unit = times[-1].lower()
                if unit not in convert_map:
                    raise ValueError("Invalid unit")
                remaining = int(times[:-1]) * convert_map[unit]
        except (ValueError, KeyError, IndexError):
            return await ctx.send(
                view=_timer_view("Timer", "Invalid time input. Use e.g. `30s`, `5m`, or `1h`.", f"Requested by {ctx.author.name}"),
                delete_after=5,
            )

        if remaining > 86400:
            return await ctx.send(view=_timer_view("Timer", "Timers should not exceed a day in duration.", f"Requested by {ctx.author.name}"))
        if remaining <= 0:
            return await ctx.send(view=_timer_view("Timer", "Timers do not go into negatives.", f"Requested by {ctx.author.name}"))

        footer = f"Requested by {ctx.author.name}"
        message = await ctx.send(view=_timer_view(title, _format_remaining(remaining), footer))
        try:
            await message.add_reaction("⏱️")
        except discord.HTTPException:
            pass

        while remaining > 0:
            step = min(6, remaining)
            await asyncio.sleep(step)
            remaining -= step
            try:
                await message.edit(view=_timer_view(title, _format_remaining(remaining), footer))
            except discord.HTTPException:
                break

        if remaining <= 0:
            mentions = []
            try:
                fresh = await ctx.channel.fetch_message(message.id)
                if fresh.reactions:
                    reactants = [u async for u in fresh.reactions[0].users()]
                    mentions = [u.mention for u in reactants if self.bot.user and u.id != self.bot.user.id]
            except discord.HTTPException:
                pass

            end_body = f"The timer for **{title}** has ended!"
            if mentions:
                end_body += "\n" + ", ".join(mentions)
            await ctx.send(view=_timer_view(title, end_body, f"Requested by {ctx.author.name}"))


async def setup(bot):
    await bot.add_cog(Timer(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
