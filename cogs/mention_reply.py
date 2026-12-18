# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

import os
from pathlib import Path

import discord
from discord import ui
from discord.ext import commands
from utils.config import BOT_NAME, DEFAULT_PREFIX, DEVELOPER_NAME, INVITE_URL as INVITE_LINK, SUPPORT_SERVER as SUPPORT_LINK


DEFAULT_ACCENT = discord.Colour(0x010101)
FOOTER_TEXT = f"Developed by {DEVELOPER_NAME}"

_ROOT = Path(__file__).resolve().parent.parent

_banner_env = os.getenv("HELP_BANNER_URL", "").strip().lower()
SHOW_BANNER = _banner_env not in ("none", "off", "false", "0", "no")
BANNER_URL = os.getenv("HELP_BANNER_URL", "").strip() if SHOW_BANNER else ""

_BANNER_CANDIDATES = (
    _ROOT / "assets" / "banner.gif",
    _ROOT / "assets" / "banner.png",
    _ROOT / "assets" / "banner.jpg",
    _ROOT / "web" / "static" / "img" / "banner.jpg",
)
BANNER_PATH = next((p for p in _BANNER_CANDIDATES if p.exists()), None) if SHOW_BANNER else None


class MentionReply(commands.Cog):

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return

        stripped = message.content.strip()
        if stripped not in (f"<@{self.bot.user.id}>", f"<@!{self.bot.user.id}>"):
            return

        try:
            prefix = await self.bot.get_prefix(message)
            if isinstance(prefix, (list, tuple)):
                prefix = [p for p in prefix if not p.startswith("<@")]
                prefix = prefix[0] if prefix else DEFAULT_PREFIX
        except Exception:
            prefix = DEFAULT_PREFIX

        me = self.bot.user
        avatar = me.display_avatar.url

        view = ui.LayoutView(timeout=None)
        container = ui.Container(accent_color=DEFAULT_ACCENT)
        container.add_item(ui.Section(
            ui.TextDisplay(
                f"### {me.display_name} here!\n"
                f"> This server uses `{prefix}` as its prefix.\n"
                f"> You can also mention me: {me.mention}"
            ),
            accessory=ui.Thumbnail(media=avatar),
        ))
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.ActionRow(
            ui.Button(label="Support Server", url=SUPPORT_LINK, style=discord.ButtonStyle.link),
            ui.Button(label="Invite", url=INVITE_LINK, style=discord.ButtonStyle.link),
        ))
        container.add_item(ui.TextDisplay(f"-# Use setprefix to change the server prefix \u2022 {FOOTER_TEXT}"))
        view.add_item(container)

        try:
            await message.reply(view=view, mention_author=False)
        except discord.Forbidden:
            pass
        except discord.HTTPException:
            try:
                await message.channel.send(view=view)
            except Exception:
                pass
        except Exception as e:
            print(f"[MentionReply] Error: {e}")


async def setup(bot: commands.Bot):
    await bot.add_cog(MentionReply(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
