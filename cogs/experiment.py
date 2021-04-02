import logging
import os
import asyncio
import psutil
import coc
import discord
import pytz
from discord.ext import commands
from quickchart import QuickChart

log = logging.getLogger(__name__)


class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot
        self.process = psutil.Process()

    @commands.command()
    async def abc(self, ctx, clan_tag):
        w = await self.bot.coc.get_current_war(clan_tag, war_round=coc.WarRound.previous_war)
        print(w)

    def change_time(self, time):
        res = []
        for x in time:
            my_timestamp = x
            old_timezone = pytz.timezone("UTC")
            new_timezone = pytz.timezone("Asia/Kolkata")
            new_timezone_timestamp = old_timezone.localize(my_timestamp).astimezone(new_timezone)
            res.append(new_timezone_timestamp.strftime("%H:%M%p"))
        print(res)
        return res

    @commands.command()
    async def test(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not coc.utils.is_valid_tag(clan_tag):
            return await ctx.send("**Please give me the correct tag!**")
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send("**Clan for provided tag doesn't exist. Please check your tag!**")

        query = """SELECT DATE_TRUNC('hour', recorded_at), COUNT(DISTINCT player_tag) AS activity_rec FROM clan_activity_tracker 
                           WHERE clan_tag = $1 AND recorded_at >= now() - INTERVAL '24 HOURS' GROUP BY 1"""
        fetch = await ctx.db.fetch(query, clan_tag)
        if len([n[0] for n in fetch]) < 6:
            return await ctx.send("**Not Enough Data Available!**\n**If this clan last online board has been started "
                                  "recently then at least wait for 6-8 hours before running this command.**")

        qc = QuickChart()
        qc.width = 1000
        qc.height = 600
        qc.device_pixel_ratio = 2.0
        a = self.change_time([n[0] for n in fetch])
        b = [n[1] for n in fetch]
        qc.config = {'type': 'line',
                     'data': {
                         'labels': a,
                         'datasets': [{
                             'label': f'{clan.name}',
                             'fontSize': 18,
                             'fontStyle': 'bold',
                             'backgroundColor': '#1FAAEA',
                             'borderColor': '#1FAAEA',
                             'lineTension': 0.4,
                             'pointRadius': 3.5,
                             'pointHoverBackgroundColor': "transparent",
                             'pointHoverBorderColor': "#FE8C85",
                             'data': b,
                             'fill': False,
                             'color': "#CCC8BC"
                         }]
                     },
                     'options': {'scales':
                         {'xAxes':
                             [{'gridLines':
                                 {
                                     'display': True,
                                     'color': "#CCC8BC",
                                     'lineWidth': 1.5,
                                     'drawTicks': True,
                                     'tickMarkLength': 3},
                                 'ticks': {
                                     'autoSkip': False,
                                     'maxRotation': 79,
                                     'fontSize': 17,
                                     'fontStyle': "bold",
                                     'fontColor': "#000000",
                                     'padding': 18, }}],
                             'yAxes':
                                 [{'gridLines':
                                     {
                                         'display': True,
                                         'color': "#CCC8BC",
                                         'lineWidth': 1.5,
                                         'drawTicks': True,
                                         'tickMarkLength': 3},
                                     'ticks': {
                                         'autoSkip': False,
                                         'maxRotation': 79,
                                         'fontSize': 17,
                                         'fontStyle': "bold",
                                         'fontColor': "#000000",
                                         'padding': 18, }}]},
                         'title': {
                             'display': True,
                             'fontSize': 20,
                             'fontStyle': 'bold',
                             'color': "#CCC8BC",
                             'text': "Members Activity Recorded for Last 24 Hours",
                         }
                     }
                     }
        abc = "player_name"
        qc.to_file(f'{abc}.png')
        await ctx.send(file=discord.File(f'{abc}.png'))
        os.remove(f"{abc}.png")

    @test.before_invoke
    async def before_test_invoke(self, ctx):
        await ctx.trigger_typing()

    # async def player_syncer(self):
    #     now = datetime.utcnow()
    #     week_day = now.strftime("%A").lower()
    #
    #     query = "SELECT DISTINCT player_tag FROM last_online_data WHERE clan_tag IS NOT NULL"
    #     fetch = await self.bot.db.fetch(query)
    #
    #     to_insert = []
    #     log.info(f'Starting loop for player updates. {len(fetch)} players to update!')
    #     start = time.perf_counter()
    #     async for player in self.bot.coc.get_players((n[0] for n in fetch), update_cache=False):
    #         to_insert.append({
    #             'player_tag': player.tag,
    #             'donation': player.donations,
    #             'receive': player.received,
    #         })
    #         await asyncio.sleep(0.01)
    #     if week_day == 'sunday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'monday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'tuesday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'wednesday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'thursday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'friday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     elif week_day == 'saturday':
    #         query = """UPDATE last_online_data
    #                    SET donations   = x.donation,
    #                        receive     = x.receive
    #                    FROM (SELECT x.player_tag, x.donation, x.receive
    #                    FROM jsonb_to_recordset($1::jsonb)
    #                    AS x (player_tag TEXT, donation INTEGER, receive INTEGER))
    #                    AS x WHERE last_online_data.player_tag = x.player_tag
    #                                 """
    #     await self.bot.db.execute(query, to_insert)
    #     log.info(f'Loop for event updates finished. Took {(time.perf_counter() - start) * 1000}ms')


def setup(bot):
    bot.add_cog(Experiment(bot))
