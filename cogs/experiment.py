import logging
import discord
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
import coc
from discord.ext import commands, tasks

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def test(self, ctx):
        clan = await self.bot.coc.get_clan('#LVLY9CCY')
        abc = {}
        async for member in clan.get_detailed_members():
            try:
                abc[member.tag] += {"donation": member.donations, "receive": member.received}
            except KeyError:
                abc[member.tag] = {"donation": member.donations, "receive": member.received}
        print(abc.get('#8YJ8CRQVG')['donation'])


def setup(bot):
    bot.add_cog(experiment(bot))
