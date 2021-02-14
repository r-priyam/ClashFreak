import discord
from discord.ext import commands
import coc
import pytz
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
from cogs.utils.emojis import townhall_emoji, th13numbers
from cogs.utils.colours import clan_embed_colour
import logging
IST = pytz.timezone('Asia/Kolkata')

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # @commands.command(pass_context=True)
    # async def test(self, ctx):
    #     war = await self.bot.coc.get_current_war('#LVLY9CCY', cwl_round=coc.WarRound.current_preparation)
    #     war1 = await self.bot.coc.get_current_war('#LVLY9CCY', cwl_round=coc.WarRound.current_war)
    #     print(war.clan.name, war.opponent.name)
    #     print(war1.clan.name, war1.opponent.name)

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

    # @commands.command()
    # async def test(self):
    #     query_lastonline = await self.bot.db.fetch(
    #         """SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
    #     tags = [n[0] for n in query_lastonline]
    #     for x in tags:
    #         clan = await self.bot.coc_last_online.get_clan(x)
    #         async for member in clan.get_detailed_members():
    #             player_check = await self.bot.db.fetch("SELECT player_name FROM last_online_data WHERE player_tag=$1",
    #                                                    member.tag)
    #             if not player_check:
    #                 await self.bot.db.execute(
    #                     "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)"
    #                     "VALUES ($1, $2, $3, $4, $5)", clan.name, clan.tag, member.name, member.tag, None)
    #             else:
    #                 query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"
    #                 await self.bot.db.execute(query_update, clan.name, clan.tag, member.tag)
    #     print('Clan Members checked Successfully!')
    @commands.command()
    async def test(self, ctx):
        a = await self.bot.coc.get_current_war('#2YGJV2JJJ')
        print(a.opponent.tag, a.state, a.league_group.state)


def setup(bot):
    bot.add_cog(experiment(bot))
