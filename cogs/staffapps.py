# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""Staff - staff application forms. Members run `staff apply`, answer questions in DM,
and the application is posted to a review channel with Accept / Deny buttons."""
from __future__ import annotations

import asyncio

import discord
from discord import ui
from discord.ext import commands

from utils import hx_store as store

NS = "staff"
DEFAULT_QUESTIONS = [
    "Why do you want to join the staff team?",
    "How old are you and what is your timezone?",
    "Do you have any previous moderation experience?",
]
ACCENT = discord.Colour(0x010101)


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


class ReviewView(ui.LayoutView):
    def __init__(
        self,
        user_id: int,
        applicant_name: str,
        applicant_avatar: str,
        qa_pairs: list[tuple[str, str]],
        decision: str | None = None,
    ):
        super().__init__(timeout=None)
        container = ui.Container(accent_color=ACCENT)
        qa_text = "\n\n".join(f"**{q[:250]}**\n{a}" for q, a in qa_pairs) or "No answers recorded."
        container.add_item(ui.Section(
            ui.TextDisplay(f"### New staff application\n**Applicant:** {applicant_name}"),
            accessory=ui.Thumbnail(media=applicant_avatar),
        ))
        container.add_item(ui.Separator(visible=True))
        container.add_item(ui.TextDisplay(qa_text[:3500]))
        container.add_item(ui.Separator(visible=True))
        if decision:
            container.add_item(ui.TextDisplay(f"**Decision:** {decision}"))
        else:
            container.add_item(ui.ActionRow(
                ui.Button(label="Accept", style=discord.ButtonStyle.secondary, custom_id=f"zyexstaff:accept:{user_id}"),
                ui.Button(label="Deny", style=discord.ButtonStyle.danger, custom_id=f"zyexstaff:deny:{user_id}"),
            ))
        container.add_item(ui.TextDisplay(f"-# User ID: {user_id}"))
        self.add_item(container)


class Staff(commands.Cog, name="Staff"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._busy: set[tuple[int, int]] = set()

    async def _cfg(self, guild_id: int) -> dict:
        cfg = await store.get(NS, f"cfg:{guild_id}", None) or {}
        cfg.setdefault("questions", list(DEFAULT_QUESTIONS))
        return cfg

    async def _save(self, guild_id: int, cfg: dict):
        await store.put(NS, f"cfg:{guild_id}", cfg)

    @commands.group(name="staff", invoke_without_command=True)
    @commands.guild_only()
    async def staff(self, ctx):
        p = ctx.clean_prefix
        await ctx.send(view=_v2_card(
            "Staff applications",
            (
                f"`{p}staff apply` start an application\n"
                f"`{p}staff setup` / `channel` / `role` / `question add|remove` / `questions`\n"
                f"`{p}staff list` / `accept` / `deny` / `disable`"
            ),
        ))

    @staff.command(name="setup")
    @commands.has_permissions(manage_guild=True)
    async def st_setup(self, ctx, channel: discord.TextChannel, role: discord.Role = None):
        cfg = await self._cfg(ctx.guild.id)
        cfg["channel"] = channel.id
        if role:
            cfg["role"] = role.id
        await self._save(ctx.guild.id, cfg)
        await ctx.send(view=_v2_card("Staff applications", f"Staff applications are on. Reviews go to {channel.mention}."))

    @staff.command(name="channel")
    @commands.has_permissions(manage_guild=True)
    async def st_channel(self, ctx, channel: discord.TextChannel):
        await self.st_setup(ctx, channel)

    @staff.command(name="role")
    @commands.has_permissions(manage_guild=True)
    async def st_role(self, ctx, role: discord.Role):
        cfg = await self._cfg(ctx.guild.id)
        cfg["role"] = role.id
        await self._save(ctx.guild.id, cfg)
        await ctx.send(view=_v2_card("Staff applications", f"Accepted applicants will receive {role.mention}."), allowed_mentions=discord.AllowedMentions.none())

    @staff.group(name="question", invoke_without_command=True)
    @commands.has_permissions(manage_guild=True)
    async def st_question(self, ctx):
        await ctx.send(view=_v2_card("Staff questions", "Use `staff question add <text>` or `staff question remove <number>`."))

    @st_question.command(name="add")
    @commands.has_permissions(manage_guild=True)
    async def st_q_add(self, ctx, *, text: str):
        cfg = await self._cfg(ctx.guild.id)
        if len(cfg["questions"]) >= 10:
            return await ctx.send(view=_v2_card("Staff questions", "Maximum 10 questions."))
        cfg["questions"].append(text[:300])
        await self._save(ctx.guild.id, cfg)
        await ctx.send(view=_v2_card("Staff questions", f"Added question #{len(cfg['questions'])}."))

    @st_question.command(name="remove")
    @commands.has_permissions(manage_guild=True)
    async def st_q_remove(self, ctx, number: int):
        cfg = await self._cfg(ctx.guild.id)
        if not 1 <= number <= len(cfg["questions"]):
            return await ctx.send(view=_v2_card("Staff questions", "Invalid question number."))
        cfg["questions"].pop(number - 1)
        await self._save(ctx.guild.id, cfg)
        await ctx.send(view=_v2_card("Staff questions", "Question removed."))

    @staff.command(name="questions")
    async def st_questions(self, ctx):
        cfg = await self._cfg(ctx.guild.id)
        body = "\n".join(f"**{i}.** {q}" for i, q in enumerate(cfg["questions"], 1)) or "No questions set."
        await ctx.send(view=_v2_card("Application questions", body))

    @staff.command(name="apply")
    @commands.cooldown(1, 60, commands.BucketType.user)
    async def st_apply(self, ctx):
        cfg = await self._cfg(ctx.guild.id)
        ch = ctx.guild.get_channel(cfg.get("channel", 0))
        if ch is None:
            return await ctx.send(view=_v2_card("Staff applications", "Staff applications are not set up. An admin must run `staff setup #channel`."))
        existing = await store.get(NS, f"app:{ctx.guild.id}:{ctx.author.id}")
        if existing and existing.get("status") == "pending":
            return await ctx.send(view=_v2_card("Staff applications", "You already have a pending application."))
        key = (ctx.guild.id, ctx.author.id)
        if key in self._busy:
            return await ctx.send(view=_v2_card("Staff applications", "You are already filling an application, check your DMs."))
        try:
            dm = await ctx.author.create_dm()
            await dm.send(view=_v2_card(f"Staff application for {ctx.guild.name}", "Answer each question. You have 5 minutes per question."))
        except discord.HTTPException:
            return await ctx.send(view=_v2_card("Staff applications", "I can't DM you. Please open your DMs and try again."))
        await ctx.send(view=_v2_card("Staff applications", "Check your DMs to continue your application."))
        self._busy.add(key)
        answers = []
        try:
            for i, q in enumerate(cfg["questions"], 1):
                await dm.send(view=_v2_card(f"Question {i}/{len(cfg['questions'])}", q))
                try:
                    m = await self.bot.wait_for(
                        "message", timeout=300,
                        check=lambda m: m.author.id == ctx.author.id and m.channel.id == dm.id)
                except asyncio.TimeoutError:
                    return await dm.send(view=_v2_card("Staff applications", "Application cancelled (timed out)."))
                answers.append(m.content[:900] or "(no text)")
        finally:
            self._busy.discard(key)
        await store.put(NS, f"app:{ctx.guild.id}:{ctx.author.id}", {
            "status": "pending",
            "answers": answers,
            "questions": list(cfg["questions"]),
            "applicant_name": str(ctx.author),
            "applicant_avatar": ctx.author.display_avatar.url,
        })
        view = ReviewView(
            ctx.author.id,
            str(ctx.author),
            ctx.author.display_avatar.url,
            list(zip(cfg["questions"], answers)),
        )
        await ch.send(view=view)
        await dm.send(view=_v2_card("Staff applications", "Your application was submitted. Staff will review it soon."))

    async def _decide(self, guild: discord.Guild, user_id: int, accept: bool, reviewer: discord.abc.User) -> str:
        app = await store.get(NS, f"app:{guild.id}:{user_id}")
        if not app or app.get("status") != "pending":
            return "No pending application for that user."
        app["status"] = "accepted" if accept else "denied"
        await store.put(NS, f"app:{guild.id}:{user_id}", app)
        member = guild.get_member(user_id)
        if accept and member:
            cfg = await self._cfg(guild.id)
            role = guild.get_role(cfg.get("role", 0))
            if role:
                try:
                    await member.add_roles(role, reason=f"Staff application accepted by {reviewer}")
                except discord.HTTPException:
                    pass
        if member:
            try:
                await member.send(view=_v2_card(
                    f"Staff application — {guild.name}",
                    f"Your staff application in **{guild.name}** was **{'accepted' if accept else 'denied'}**.",
                ))
            except discord.HTTPException:
                pass
        return f"Application {'accepted' if accept else 'denied'}."

    @staff.command(name="accept")
    @commands.has_permissions(manage_guild=True)
    async def st_accept(self, ctx, member: discord.Member):
        await ctx.send(view=_v2_card("Staff applications", await self._decide(ctx.guild, member.id, True, ctx.author)))

    @staff.command(name="deny")
    @commands.has_permissions(manage_guild=True)
    async def st_deny(self, ctx, member: discord.Member):
        await ctx.send(view=_v2_card("Staff applications", await self._decide(ctx.guild, member.id, False, ctx.author)))

    @staff.command(name="list")
    @commands.has_permissions(manage_guild=True)
    async def st_list(self, ctx):
        rows = await store.items(NS, f"app:{ctx.guild.id}:")
        pend = [k.split(":")[-1] for k, v in rows if v.get("status") == "pending"]
        body = "Pending: " + (", ".join(f"<@{u}>" for u in pend) if pend else "none")
        await ctx.send(view=_v2_card("Pending Applications", body), allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="disable")
    @commands.has_permissions(manage_guild=True)
    async def st_disable(self, ctx):
        await store.delete(NS, f"cfg:{ctx.guild.id}")
        await ctx.send(view=_v2_card("Staff applications", "Staff applications disabled and reset."))

    @commands.Cog.listener()
    async def on_interaction(self, interaction: discord.Interaction):
        if interaction.type != discord.InteractionType.component:
            return
        cid = str((interaction.data or {}).get("custom_id", ""))
        if not (cid.startswith("zyexstaff:") or cid.startswith("hxstaff:")) or not interaction.guild:
            return
        if not interaction.user.guild_permissions.manage_guild:
            return await interaction.response.send_message(
                view=_v2_card("Permission Denied", "You need Manage Server to review applications."),
                ephemeral=True,
            )
        _, action, uid = cid.split(":")
        user_id = int(uid)
        text = await self._decide(interaction.guild, user_id, action == "accept", interaction.user)
        app = await store.get(NS, f"app:{interaction.guild.id}:{user_id}") or {}
        qa_pairs = list(zip(app.get("questions", []), app.get("answers", [])))
        updated_view = ReviewView(
            user_id=user_id,
            applicant_name=app.get("applicant_name", f"<@{user_id}>"),
            applicant_avatar=app.get("applicant_avatar") or interaction.client.user.display_avatar.url,
            qa_pairs=qa_pairs,
            decision=f"{text} (by {interaction.user.mention})",
        )
        await interaction.response.edit_message(view=updated_view)


async def setup(bot):
    await bot.add_cog(Staff(bot))

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
