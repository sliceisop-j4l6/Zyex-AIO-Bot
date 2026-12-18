# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""LastFm - connect a Last.fm account and view listening charts.
Needs the LASTFM_API_KEY environment variable (free key from last.fm/api)."""
from __future__ import annotations

import os

import aiohttp
import discord
from discord import ui
from discord.ext import commands

from utils import hx_store as store

API = "https://ws.audioscrobbler.com/2.0/"
PERIODS = {"week": "7day", "month": "1month", "3months": "3month", "6months": "6month", "year": "12month", "all": "overall"}
COLOUR = discord.Colour(0x010101)


def _v2_card(title: str, body: str, thumb: str | None = None, footer: str | None = None) -> ui.LayoutView:
    view = ui.LayoutView(timeout=None)
    container = ui.Container(accent_color=COLOUR)
    if thumb:
        container.add_item(ui.Section(
            ui.TextDisplay(f"### {title}\n{body}"),
            accessory=ui.Thumbnail(media=thumb),
        ))
    else:
        container.add_item(ui.TextDisplay(f"### {title}"))
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(body))
    if footer:
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(f"-# {footer}"))
    view.add_item(container)
    return view


class LastFm(commands.Cog, name="LastFm"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def _call(self, method: str, **params):
        key = os.getenv("LASTFM_API_KEY")
        if not key:
            raise commands.CommandError("The bot owner has not set `LASTFM_API_KEY` yet, so LastFm is off.")
        params.update(method=method, api_key=key, format="json")
        async with aiohttp.ClientSession() as s:
            async with s.get(API, params=params, timeout=aiohttp.ClientTimeout(total=15)) as r:
                data = await r.json(content_type=None)
        if isinstance(data, dict) and data.get("error"):
            raise commands.CommandError(f"Last.fm: {data.get('message', 'request failed')}")
        return data

    async def _user(self, ctx, member: discord.Member | None) -> str:
        target = member or ctx.author
        name = await store.get("lastfm", target.id)
        if not name:
            who = "You have" if target == ctx.author else f"{target.display_name} has"
            raise commands.CommandError(f"{who} not linked a Last.fm account. Use `{ctx.clean_prefix}lastfm set <username>`.")
        return name

    @commands.group(name="lastfm", aliases=["lfm"], invoke_without_command=True)
    async def lastfm(self, ctx: commands.Context):
        await ctx.send(view=_v2_card(
            "LastFm",
            (
                f"`{ctx.clean_prefix}lastfm set <username>` link your account\n"
                f"`{ctx.clean_prefix}lastfm profile` / `nowplaying` / `recent`\n"
                f"`{ctx.clean_prefix}lastfm topartists|toptracks|topalbums [week|month|3months|6months|year|all]`\n"
                f"`{ctx.clean_prefix}lastfm remove` unlink"
            ),
        ))

    @lastfm.command(name="set")
    async def lf_set(self, ctx, username: str):
        await self._call("user.getinfo", user=username)
        await store.put("lastfm", ctx.author.id, username)
        await ctx.send(view=_v2_card("LastFm", f"Linked your Last.fm account: **{username}**"))

    @lastfm.command(name="remove", aliases=["unlink"])
    async def lf_remove(self, ctx):
        await store.delete("lastfm", ctx.author.id)
        await ctx.send(view=_v2_card("LastFm", "Your Last.fm account has been unlinked."))

    @lastfm.command(name="profile")
    async def lf_profile(self, ctx, member: discord.Member = None):
        user = await self._user(ctx, member)
        u = (await self._call("user.getinfo", user=user))["user"]
        title = f"[{u.get('realname') or u['name']}]({u['url']})"
        body = (
            f"**Scrobbles:** `{int(u['playcount']):,}`\n"
            f"**Artists:** `{int(u.get('artist_count', 0)):,}`\n"
            f"**Tracks:** `{int(u.get('track_count', 0)):,}`"
        )
        thumb = u["image"][-1].get("#text") if u.get("image") else None
        await ctx.send(view=_v2_card(title, body, thumb=thumb or None))

    @lastfm.command(name="nowplaying", aliases=["np"])
    async def lf_np(self, ctx, member: discord.Member = None):
        user = await self._user(ctx, member)
        t = (await self._call("user.getrecenttracks", user=user, limit=1))["recenttracks"]["track"]
        t = t[0] if isinstance(t, list) and t else None
        if not t:
            return await ctx.send(view=_v2_card("LastFm", "No scrobbles yet."))
        live = t.get("@attr", {}).get("nowplaying") == "true"
        title = f"[{t['name']}]({t['url']})"
        body = f"**{t['artist']['#text']}** \u2022 {t['album']['#text'] or 'Single'}"
        thumb = t["image"][-1].get("#text") if t.get("image") else None
        await ctx.send(view=_v2_card(title, body, thumb=thumb or None, footer=f"{user} \u2022 {'Now playing' if live else 'Last played'}"))

    @lastfm.command(name="recent")
    async def lf_recent(self, ctx, member: discord.Member = None):
        user = await self._user(ctx, member)
        tr = (await self._call("user.getrecenttracks", user=user, limit=10))["recenttracks"]["track"]
        lines = [f"**{i}.** {t['artist']['#text']} \u2013 [{t['name']}]({t['url']})" for i, t in enumerate(tr, 1)]
        await ctx.send(view=_v2_card(f"Recent tracks \u2022 {user}", "\n".join(lines) or "Nothing yet."))

    async def _top(self, ctx, kind: str, period: str):
        period = period.lower()
        if period not in PERIODS:
            raise commands.CommandError("Period must be one of: " + ", ".join(PERIODS))
        user = await self._user(ctx, None)
        method = {"artists": "user.gettopartists", "tracks": "user.gettoptracks", "albums": "user.gettopalbums"}[kind]
        data = await self._call(method, user=user, period=PERIODS[period], limit=10)
        root = data[f"top{kind}"][kind[:-1]]
        lines = []
        for i, x in enumerate(root, 1):
            extra = f" \u2013 {x['artist']['name']}" if kind != "artists" else ""
            lines.append(f"**{i}.** [{x['name']}]({x['url']}){extra} \u2022 {x['playcount']} plays")
        await ctx.send(view=_v2_card(f"Top {kind} \u2022 {user} \u2022 {period}", "\n".join(lines) or "No data."))

    @lastfm.command(name="topartists")
    async def lf_ta(self, ctx, period: str = "month"):
        await self._top(ctx, "artists", period)

    @lastfm.command(name="toptracks")
    async def lf_tt(self, ctx, period: str = "month"):
        await self._top(ctx, "tracks", period)

    @lastfm.command(name="topalbums")
    async def lf_tal(self, ctx, period: str = "month"):
        await self._top(ctx, "albums", period)

    async def cog_command_error(self, ctx, error):
        if isinstance(error, commands.CommandError) and not isinstance(
                error, (commands.MissingPermissions, commands.CommandNotFound, commands.MemberNotFound,
                        commands.MissingRequiredArgument, commands.BadArgument)):
            msg = str(getattr(error, "original", error))
            await ctx.send(view=_v2_card("LastFm Error", msg[:1900]))
            ctx.command_failed = True


async def setup(bot):
    await bot.add_cog(LastFm(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
