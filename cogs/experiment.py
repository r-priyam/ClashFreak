import discord
from discord.ext import commands
import coc
import pytz
import datetime
from cogs.utils.time_danny import human_timedelta
from cogs.utils.emojis import townhall_emoji, th13numbers
from cogs.utils.colours import clan_embed_colour
import logging
IST = pytz.timezone('Asia/Kolkata')

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # @commands.command()
    # async def test(self, ctx):
    #     if datetime.datetime.now(IST).strftime("%d") == "18":
    #         print(datetime.datetime.now(IST).strftime("%H %M"))

    # @commands.command()
    # async def test(self, ctx):
    #     clan = await self.bot.coc.get_warlog('#LVLY9CCY')
    #     embeds = []
    #     max = 25
    #     e = discord.Embed(title="", description="")
    #     embeds.append(e)
    #     for x in clan:
    #         if len(e.description.splitlines()) >= max:
    #             e = discord.Embed(title="", description="")
    #             embeds.append(e)
    #         if x.is_league_entry is True:
    #             continue
    #         else:
    #             e.description += f'{x.opponent}\n{x.result}\n'
    #     await ctx.send(embed=embeds[0])


def setup(bot):
    bot.add_cog(experiment(bot))
