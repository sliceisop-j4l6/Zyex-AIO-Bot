# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""
Shared CV2 (Component V2) utilities for the bot.
Provides a helper to build Container objects since Container()
items can be added cleanly via .add_item().
"""

import discord
from discord.ui import LayoutView, TextDisplay, Separator, Container, Section, Thumbnail, MediaGallery


DEFAULT_ACCENT = discord.Colour(0x010101)


def build_container(*items, accent_color=None):
    """Build a Container and add items to it via .add_item()."""
    container = Container(accent_color=accent_color if accent_color is not None else DEFAULT_ACCENT)
    for item in items:
        container.add_item(item)
    return container


class CV2(LayoutView):
    """Quick helper: CV2("Title", "section1", "section2", ...)"""
    def __init__(self, title, *sections, accent_color=None):
        super().__init__(timeout=None)
        items = []
        if title:
            items.append(TextDisplay(f"**{title}**"))
        for s in sections:
            text = str(s)
            if not text.strip():
                continue
            if items:
                items.append(Separator(visible=True))
            items.append(TextDisplay(text))
        if not items:
            items.append(TextDisplay("\u200b"))
        container = build_container(*items, accent_color=accent_color)
        self.add_item(container)


def add_action_rows(container, components):
    """Safely adds components to a CV2 container across multiple ActionRows."""
    from discord.ui import ActionRow
    current_row = []
    for item in components:
        if getattr(item, "type", None) and getattr(item.type, "value", 0) != 2:
            if current_row:
                container.add_item(ActionRow(*current_row))
                current_row = []
            container.add_item(ActionRow(item))
        else:
            current_row.append(item)
            if len(current_row) == 5:
                container.add_item(ActionRow(*current_row))
                current_row = []
    if current_row:
        container.add_item(ActionRow(*current_row))


class CV2Embed(CV2):
    """A CV2 container that behaves like a discord.Embed."""
    def __init__(self, title="", description="", **kwargs):
        self._title = title or ""
        self._description = description or ""
        self._fields = []
        self._footer = None
        self._thumbnail = None
        self._image = None
        self._author = None
        self.color = kwargs.get("color", kwargs.get("colour", DEFAULT_ACCENT))
        super().__init__(self._title, self._description, accent_color=self.color)
        self._rebuild()

    def _rebuild(self):
        self.clear_items()
        header_parts = []
        if self._author:
            header_parts.append(f"-# {self._author}")
        if self._title:
            header_parts.append(f"**{self._title}**")
        if self._description:
            header_parts.append(self._description)

        container = Container(accent_color=self.color)
        header_text = "\n".join(p for p in header_parts if p.strip())
        if header_text:
            if self._thumbnail:
                container.add_item(Section(
                    TextDisplay(header_text),
                    accessory=Thumbnail(media=self._thumbnail),
                ))
            else:
                container.add_item(TextDisplay(header_text))

        for name, value in self._fields:
            if len(container.children) > 0:
                container.add_item(Separator(visible=True))
            container.add_item(TextDisplay(f"**{name}**\n{value}"))

        if self._image:
            container.add_item(MediaGallery(discord.MediaGalleryItem(media=self._image)))

        if self._footer:
            if len(container.children) > 0:
                container.add_item(Separator(visible=True))
            container.add_item(TextDisplay(f"-# {self._footer}"))

        if len(container.children) == 0:
            container.add_item(TextDisplay("\u200b"))
        self.add_item(container)

    def add_field(self, name, value, inline=False, **kwargs):
        self._fields.append((name, value))
        self._rebuild()
        return self

    def set_footer(self, text=None, icon_url=None, **kwargs):
        if text:
            self._footer = text
            self._rebuild()
        return self

    def set_thumbnail(self, url=None, **kwargs):
        if url:
            self._thumbnail = url
            self._rebuild()
        return self

    def set_author(self, name=None, url=None, icon_url=None, **kwargs):
        if name:
            self._author = name
            self._rebuild()
        return self

    def set_image(self, url=None, **kwargs):
        if url:
            self._image = url
            self._rebuild()
        return self

    def to_dict(self):
        return {"title": self._title, "description": self._description}

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
