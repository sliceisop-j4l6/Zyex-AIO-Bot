# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""LiveLeaderboard - a chat leaderboard message that keeps itself updated (top 10 chatters).
Periods: alltime, today, week."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import aiosqlite
import discord
from discord import ui
from discord.ext import commands, tasks

from utils import hx_store as store

DB = Path("db") / "liveleaderboard.db"
NS = "llb"
PERIODS = ("alltime", "today", "week")
TITLES = {"alltime": "All-time", "today": "Today", "week": "Last 7 days"}
ACCENT = discord.Colour(0x010101)


def _day(offset: int = 0) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=offset)).strftime("%Y-%m-%d")


def _v2_card(title: str, body: str, footer: str | None = None) -> ui.LayoutView:
    view = ui.LayoutView(timeout=None)
    container = ui.Container(accent_color=ACCENT)
    container.add_item(ui.TextDisplay(f"### {title}"))
    container.add_item(ui.Separator(visible=True))
    container.add_item(ui.TextDisplay(body))
    if footer:
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(f"-# {footer}"))
    view.add_item(container)
    return view


class LiveLeaderboard(commands.Cog, name="LiveLeaderboard"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.pending: dict[tuple[int, int, str], int] = defaultdict(int)
        self.flush_and_update.start()

    def cog_unload(self):
        self.flush_and_update.cancel()

    async def _db(self):
        DB.parent.mkdir(parents=True, exist_ok=True)
        db = await aiosqlite.connect(DB)
        await db.execute("CREATE TABLE IF NOT EXISTS counts(guild INTEGER, user INTEGER, day TEXT, n INTEGER, PRIMARY KEY(guild,user,day))")
        return db

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.guild and not message.author.bot:
            self.pending[(message.guild.id, message.author.id, _day())] += 1

    async def _flush(self):
        if not self.pending:
            return
        batch, self.pending = self.pending, defaultdict(int)
        async with await self._db() as db:
            for (g, u, d), n in batch.items():
                await db.execute(
                    "INSERT INTO counts(guild,user,day,n) VALUES(?,?,?,?) ON CONFLICT(guild,user,day) DO UPDATE SET n=n+excluded.n",
                    (g, u, d, n))
            await db.commit()

    async def _top(self, guild_id: int, period: str):
        q, args = "SELECT user, SUM(n) t FROM counts WHERE guild=?", [guild_id]
        if period == "today":
            q += " AND day=?"
            args.append(_day())
        elif period == "week":
            q += " AND day>=?"
            args.append(_day(6))
        q += " GROUP BY user ORDER BY t DESC LIMIT 10"
        async with await self._db() as db:
            cur = await db.execute(q, args)
            return await cur.fetchall()

    async def _view(self, guild: discord.Guild, period: str) -> ui.LayoutView:
        rows = await self._top(guild.id, period)
        medals = ["\U0001F947", "\U0001F948", "\U0001F949"]
        lines = [f"{medals[i] if i < 3 else f'`{i + 1}.`'} <@{u}> \u2022 **{t:,}** messages" for i, (u, t) in enumerate(rows)]
        ts = int(discord.utils.utcnow().timestamp())
        return _v2_card(
            f"{guild.name} \u2022 Live Leaderboard ({TITLES[period]})",
            "\n".join(lines) or "No messages counted yet.",
            footer=f"Updates every minute \u2022 Last updated <t:{ts}:R>",
        )

    async def _refresh(self, key: str, cfg: dict):
        guild = self.bot.get_guild(cfg["guild"])
        ch = guild.get_channel(cfg["channel"]) if guild else None
        if ch is None:
            return
        view = await self._view(guild, cfg["period"])
        try:
            msg = await ch.fetch_message(cfg["message"])
            await msg.edit(view=view)
        except (discord.NotFound, discord.HTTPException):
            try:
                msg = await ch.send(view=view)
                cfg["message"] = msg.id
                await store.put(NS, key, cfg)
            except discord.HTTPException:
                pass

    @tasks.loop(seconds=60)
    async def flush_and_update(self):
        await self._flush()
        for key, cfg in await store.items(NS):
            await self._refresh(key, cfg)

    @flush_and_update.before_loop
    async def _wait(self):
        await self.bot.wait_until_ready()

    @commands.group(name="liveleaderboard", aliases=["llb"], invoke_without_command=True)
    @commands.guild_only()
    async def liveleaderboard(self, ctx):
        p = ctx.clean_prefix
        await ctx.send(view=_v2_card(
            "LiveLeaderboard",
            (
                f"`{p}liveleaderboard setup #channel [alltime|today|week]`\n"
                f"`{p}liveleaderboard type #channel <period>` \u2022 `refresh` \u2022 `list` \u2022 `remove #channel`"
            ),
        ))

    @liveleaderboard.command(name="setup")
    @commands.has_permissions(manage_guild=True)
    async def llb_setup(self, ctx, channel: discord.TextChannel, period: str = "alltime"):
        period = period.lower()
        if period not in PERIODS:
            return await ctx.send(view=_v2_card("LiveLeaderboard", "Period must be `alltime`, `today` or `week`."))
        await self._flush()
        msg = await channel.send(view=await self._view(ctx.guild, period))
        await store.put(NS, f"{ctx.guild.id}:{channel.id}",
                        {"guild": ctx.guild.id, "channel": channel.id, "message": msg.id, "period": period})
        await ctx.send(view=_v2_card("LiveLeaderboard", f"Live leaderboard created in {channel.mention}."))

    @liveleaderboard.command(name="type")
    @commands.has_permissions(manage_guild=True)
    async def llb_type(self, ctx, channel: discord.TextChannel, period: str):
        key = f"{ctx.guild.id}:{channel.id}"
        cfg = await store.get(NS, key)
        if not cfg or period.lower() not in PERIODS:
            return await ctx.send(view=_v2_card("LiveLeaderboard", "No leaderboard there, or invalid period (`alltime`, `today`, `week`)."))
        cfg["period"] = period.lower()
        await store.put(NS, key, cfg)
        await self._refresh(key, cfg)
        await ctx.send(view=_v2_card("LiveLeaderboard", "Leaderboard type updated."))

    @liveleaderboard.command(name="refresh")
    @commands.has_permissions(manage_guild=True)
    async def llb_refresh(self, ctx):
        await self._flush()
        for key, cfg in await store.items(NS, f"{ctx.guild.id}:"):
            await self._refresh(key, cfg)
        await ctx.send(view=_v2_card("LiveLeaderboard", "Refreshed."))

    @liveleaderboard.command(name="list")
    @commands.has_permissions(manage_guild=True)
    async def llb_list(self, ctx):
        rows = await store.items(NS, f"{ctx.guild.id}:")
        body = "\n".join(f"<#{c['channel']}> \u2022 {c['period']}" for _, c in rows) or "No live leaderboards."
        await ctx.send(view=_v2_card("Live Leaderboards", body))

    @liveleaderboard.command(name="remove")
    @commands.has_permissions(manage_guild=True)
    async def llb_remove(self, ctx, channel: discord.TextChannel):
        key = f"{ctx.guild.id}:{channel.id}"
        cfg = await store.get(NS, key)
        if not cfg:
            return await ctx.send(view=_v2_card("LiveLeaderboard", "No live leaderboard in that channel."))
        try:
            m = await channel.fetch_message(cfg["message"])
            await m.delete()
        except discord.HTTPException:
            pass
        await store.delete(NS, key)
        await ctx.send(view=_v2_card("LiveLeaderboard", "Live leaderboard removed."))


async def setup(bot):
    await bot.add_cog(LiveLeaderboard(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
