# https://github.com/Rapptz/RoboDanny/blob/rewrite/cogs/utils/context.py
from __future__ import annotations

from typing import Optional

import discord
from discord.ext import commands
from discord.slash import context

from cogs.utils.helper_classes import EmbedHelper


class _ContextDBAcquire:
    __slots__ = ("ctx", "timeout")

    def __init__(self, ctx, timeout):
        self.ctx = ctx
        self.timeout = timeout

    def __await__(self):
        # noinspection PyProtectedMember
        return self.ctx._acquire(self.timeout).__await__()

    async def __aenter__(self):
        # noinspection PyProtectedMember
        await self.ctx._acquire(self.timeout)
        return self.ctx.db

    async def __aexit__(self, *args):
        await self.ctx.release()


class ConfirmationView(discord.ui.View):
    def __init__(self, *, timeout: float, author_id: int, reacquire: bool, ctx, delete_after: bool) -> None:
        super().__init__(timeout=timeout)
        self.value: Optional[bool] = None
        self.delete_after: bool = delete_after
        self.author_id: int = author_id
        self.ctx: Context = ctx
        self.reacquire: bool = reacquire
        self.message: Optional[discord.Message] = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id == self.author_id:
            return True
        await interaction.response.send_message("This confirmation dialog is not for you.", ephemeral=True)
        return False

    async def on_timeout(self) -> None:
        if self.reacquire:
            await self.ctx.acquire()
        if self.delete_after and self.message:
            await self.message.delete()

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green)
    async def confirm(self, button: discord.ui.Button, interaction: discord.Interaction):
        self.value = True
        await interaction.response.defer()
        if self.delete_after:
            await interaction.delete_original_message()
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red)
    async def cancel(self, button: discord.ui.Button, interaction: discord.Interaction):
        self.value = False
        await interaction.response.defer()
        if self.delete_after:
            await interaction.delete_original_message()
        self.stop()


# noinspection PyBroadException
class Context(commands.Context):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pool = self.bot.db
        self.coc = self.bot.coc
        self._db = None
        self.green = 0x4C9A48
        self.red = 0xFF3333
        self.command_type = "normal"
        self.error_helper = EmbedHelper(self.bot)

    async def entry_to_code(self, entries):
        width = max(len(a) for a, b in entries)
        output = ["```"]
        for name, entry in entries:
            output.append(f"{name:<{width}}: {entry}")
        output.append("```")
        await self.send("\n".join(output))

    async def indented_entry_to_code(self, entries):
        width = max(len(a) for a, b in entries)
        output = ["```"]
        for name, entry in entries:
            output.append(f"\u200b{name:>{width}}: {entry}")
        output.append("```")
        await self.send("\n".join(output))

    @property
    def session(self):
        return self.bot.session

    async def prompt(
        self,
        message: str,
        *,
        timeout: float = 60.0,
        delete_after: bool = True,
        reacquire: bool = True,
        author_id: Optional[int] = None,
    ) -> Optional[bool]:
        author_id = author_id or self.author.id
        view = ConfirmationView(
            timeout=timeout,
            delete_after=delete_after,
            reacquire=reacquire,
            ctx=self,
            author_id=author_id,
        )
        view.message = await self.send(message, view=view)
        await view.wait()
        return view.value

    @staticmethod
    def tick(opt=True, label=None):
        lookup = {
            True: "<:green:770283297422835722>",
            False: "<:red:854787358394417182>",
            None: "<:red:854787358394417182>",
        }
        emoji = lookup.get(opt, "<:red:854787358394417182>")
        if label is not None:
            return f"{emoji}: {label}"
        return emoji

    async def confirm(self, opt=True):
        emoji = self.tick(opt)
        await self.message.add_reaction(emoji)

    @property
    def db(self):
        return self._db or self.pool

    async def _acquire(self, timeout):
        if self._db is None:
            self._db = await self.pool.acquire(timeout=timeout)
        return self._db

    def acquire(self, *, timeout=None):
        return _ContextDBAcquire(self, timeout)

    async def release(self):
        if self._db is not None:
            await self.bot.db.release(self._db)
            self._db = None


class SlashContext(context.InteractionContext):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pool = self.bot.db
        self.coc = self.bot.coc
        self._db = None
        self.green = 0x4C9A48
        self.red = 0xFF3333
        self.command_type = "normal"
        self.error_helper = EmbedHelper(self.bot)

    @property
    def session(self):
        return self.bot.session

    @property
    def db(self):
        return self._db or self.pool
