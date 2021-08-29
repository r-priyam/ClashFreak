from __future__ import annotations

from typing import Optional, Union

import discord

from cogs.utils.helper_classes import EmbedHelper


class SlashContext:
    """Helper context class for slash commands, Feel free to explore my noobness!"""

    __slots__ = (
        "bot",
        "interaction",
        "guild",
        "channel",
        "author",
        "admin",
        "manage_guild",
        "prefix",
        "command",
        "cog",
    )

    def __init__(self, bot, interaction, command=None) -> None:
        self.bot = bot
        self.command = command
        self.cog = None  # to get default error handler working with the slash
        self.interaction = interaction
        self.prefix = "/"
        self._from_data(interaction)

    def _from_data(self, data):
        self.guild: Optional[discord.Guild] = data.guild
        self.channel: Optional[Union[discord.abc.GuildChannel, discord.Thread]] = data.channel
        self.author: Optional[discord.Member] = data.user
        self.admin: bool = data.permissions.administrator
        self.manage_guild: bool = data.permissions.manage_guild

    @property
    def args(self):
        arguments = self.interaction.data.get("options", None)
        if not arguments:
            return None
        return [n["value"] for n in arguments]

    @property
    def db(self):
        return self.bot.db

    @property
    def coc(self):
        return self.bot.coc

    @property
    def error_helper(self):
        return EmbedHelper(self.bot)

    @property
    def green(self):
        return 0x4C9A48

    @property
    def red(self):
        return 0xFF3333

    async def send(self, **kwargs):
        if not self.interaction.response.is_done:
            await self.interaction.response.send_message(**kwargs)
            return
        await self.interaction.followup.send(**kwargs)

    async def edit(self, **kwargs):
        await self.interaction.edit_original_message(**kwargs)
