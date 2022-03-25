from __future__ import annotations

from discord.ext import commands

from .bot import ClashFreak


class Cog(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot
        self.db = bot.db
        self.coc = bot.coc
