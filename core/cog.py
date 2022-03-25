from __future__ import annotations

from .bot import ClashFreak
from discord.ext import commands


class Cog(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot
        self.db = bot.db
        self.coc = bot.coc
