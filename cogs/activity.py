import logging
import time
from io import BytesIO

import coc
import discord
import pytz
from PIL import Image
from discord.ext import commands
from quickchart import QuickChart

log = logging.getLogger(__name__)


# noinspection DuplicatedCode
class Activity(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    async def account_error(ctx):
        embed = discord.Embed(title="Error",
                              description=f"No Clan Account is Linked to your profile.",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def zero_position_error(ctx):
        e = discord.Embed(
            description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def position_error(ctx, pos):
        e = discord.Embed(
            description=f"No account is linked at {pos} position in your Profile. Run `{ctx.prefix}userinfo` to check the "
                        f"position of linked accounts. To link a new account use `{ctx.prefix}add base #BaseTag`")
        await ctx.send(embed=e)

    @staticmethod
    async def negative_error(ctx):
        e = discord.Embed(
            description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def proper_tag_error(ctx):
        embed = discord.Embed(title="Error",
                              description="You didn't give me a proper tag, Please check your tag!",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def not_found_error(ctx):
        embed = discord.Embed(title="Error",
                              description="Clan/Player for the provided tag doesn't exist. Please check your tag!",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def change_time_to_offset(time_zone, times, change_type):
        if time_zone is not None:
            new_timezone = pytz.timezone(time_zone)
        else:
            new_timezone = pytz.timezone("UTC")
        result = []
        if change_type == 'clan':
            timestamp_format = "%I:%M%p"
        else:
            timestamp_format = "%d %b"
        for x in times:
            my_timestamp = x
            new_timezone_timestamp = my_timestamp.astimezone(new_timezone).strftime(timestamp_format)
            result.append(new_timezone_timestamp)
        return result

    async def render_clan_graph(self, ctx, clan, graph_type):
        if clan.tag not in self.bot.last_online_tags:
            return await ctx.send("Clan activity hasn't been tracked as No **Last Online Board** is running or was enabled in past"
                                  " for the given clan tag!")

        start = time.perf_counter()
        query = """SELECT DATE_TRUNC('hour', recorded_at)::timestamptz, COUNT(DISTINCT player_tag) AS activity_rec FROM clan_activity_tracker 
                WHERE clan_tag = $1 AND recorded_at >= now() - INTERVAL '24 HOURS' GROUP BY 1"""
        fetch = await ctx.db.fetch(query, clan.tag)

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetch(query_user, ctx.author.id)

        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_date = "SELECT date_trunc('hour', dd)::timestamptz FROM generate_series ( now() - INTERVAL '24 HOURS', now(), '1 hour'::interval) dd"
        date_fetch = await ctx.db.fetch(query_date)
        try:
            user_zone = [n[0] for n in fetch_user][0]
        except IndexError:
            user_zone = None

        value = []
        for date in [n[0] for n in date_fetch]:
            value.append(activity_data.get(date, 0))

        if len(value) < 6:
            return await ctx.send("**Not Enough Data Available!**\n**If this clan last online board has been started "
                                  "recently then at least wait for 6-8 hours before running this command.**")

        qc = QuickChart()
        qc.width = 1000
        qc.height = 600
        qc.device_pixel_ratio = 2.0
        x_axis = await self.change_time_to_offset(user_zone, [n[0] for n in date_fetch], 'clan')
        y_axis = value
        qc.config = {'type': graph_type,
                     'data': {
                         'labels': x_axis,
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
                             'data': y_axis,
                             'fill': False,
                             'color': "#CCC8BC"
                         }]
                     },
                     'options': {'scales': {'xAxes': [{'gridLines': {'display': True,
                                                                     'color': "#CCC8BC",
                                                                     'lineWidth': 1.5,
                                                                     'drawTicks': True,
                                                                     'tickMarkLength': 3},
                                                       'ticks': {
                                                           'autoSkip': False,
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
        with Image.open(BytesIO(qc.get_bytes())) as my_image:
            output_buffer = BytesIO()
            my_image.save(output_buffer, "png")
            output_buffer.seek(0)
        if fetch_user:
            await ctx.send(f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\nTimeZone - {[n[0] for n in fetch_user][0]}',
                           file=discord.File(fp=output_buffer, filename=f"{clan.name}.png"))
        else:
            await ctx.send(
                f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\n*No Timezone set. Set your '
                f'Timezone using {ctx.prefix}timezone location to get data in your time.*',
                file=discord.File(fp=output_buffer, filename=f"{clan.name}.png"))

    async def render_player_graph(self, ctx, player, graph_type):
        start = time.perf_counter()
        query = """SELECT DATE_TRUNC('day', recorded_at)::timestamptz, COUNT(player_tag) AS activity_rec FROM clan_activity_tracker 
        WHERE player_tag = $1 AND recorded_at >= now() - INTERVAL '30 DAYS' GROUP BY 1"""
        fetch = await ctx.db.fetch(query, player.tag)

        if len([n[1] for n in fetch]) < 6:
            return await ctx.send("**Not Enough Data Available!**\n**Looks like this player wasn't tracked in the last 6"
                                  " days!**")

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetch(query_user, ctx.author.id)

        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_date = "SELECT date_trunc('day', dd)::timestamptz FROM generate_series ( now() - INTERVAL '30 DAYS', now(), '1 day'::interval) dd"
        date_fetch = await ctx.db.fetch(query_date)
        try:
            user_zone = [n[0] for n in fetch_user][0]
        except IndexError:
            user_zone = None

        value = []
        for date in [n[0] for n in date_fetch]:
            value.append(activity_data.get(date, 0))

        qc = QuickChart()
        qc.width = 1000
        qc.height = 600
        qc.device_pixel_ratio = 2.0
        x_axis = await self.change_time_to_offset(user_zone, [n[0] for n in date_fetch], 'player')
        y_axis = value
        qc.config = {'type': graph_type,
                     'data': {
                         'labels': x_axis,
                         'datasets': [{
                             'label': f'{player.name}',
                             'fontSize': 18,
                             'fontStyle': 'bold',
                             'backgroundColor': '#1FAAEA',
                             'borderColor': '#1FAAEA',
                             'lineTension': 0.4,
                             'pointRadius': 3.5,
                             'pointHoverBackgroundColor': "transparent",
                             'pointHoverBorderColor': "#FE8C85",
                             'data': y_axis,
                             'fill': False,
                             'color': "#CCC8BC"
                         }]
                     },
                     'options': {'scales': {'xAxes': [{'gridLines': {'display': True,
                                                                     'color': "#CCC8BC",
                                                                     'lineWidth': 1.5,
                                                                     'drawTicks': True,
                                                                     'tickMarkLength': 3},
                                                       'ticks': {
                                                           'autoSkip': False,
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
                                     'text': "Player Activity Recorded for Last 30 Days",
                                 }
                                 }
                     }
        with Image.open(BytesIO(qc.get_bytes())) as my_image:
            output_buffer = BytesIO()
            my_image.save(output_buffer, "png")
            output_buffer.seek(0)
        if fetch_user:
            await ctx.send(f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\nTimeZone - {[n[0] for n in fetch_user][0]}',
                           file=discord.File(fp=output_buffer, filename=f"{player.name}.png"))
        else:
            await ctx.send(
                f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\n*No Timezone set. Set your '
                f'Timezone using {ctx.prefix}timezone location to get data in your time.*',
                file=discord.File(fp=output_buffer, filename=f"{player.name}.png"))

    @commands.group()
    @commands.cooldown(2, 10, commands.BucketType.user)
    async def activity(self, ctx):
        if ctx.invoked_subcommand is not None:
            return

        await ctx.send(f"Please specify what you need.\n**Format**\n• {ctx.prefix}activity bar #ClanTag\n"
                       f"• {ctx.prefix}activity bar #PlayerTag\n• {ctx.prefix}activity line #ClanTag\n"
                       f"• {ctx.prefix}activity line #PlayerTag")

    @activity.group(name='line', invoke_without_command=True)
    async def activity_line(self, ctx, tag=None, pos=None):
        query = "SELECT tag FROM clans WHERE user_id = $1"
        if tag is pos is None:
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.account_error(ctx)
            else:
                clan_tag = [n[0] for n in fetch][0]
            clan = await ctx.coc.get_clan(clan_tag)
            await self.render_clan_graph(ctx, clan, 'line')
        elif tag is not pos is None:
            if tag.isdigit():
                pos = int(tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                fetch = await ctx.db.fetch(query, ctx.author.id)
                if not fetch:
                    return await self.account_error(ctx)
                try:
                    clan_tag = [n[0] for n in fetch][pos - 1]
                except IndexError:
                    return self.position_error(ctx, pos)
                clan = await ctx.coc.get_clan(clan_tag)
                await self.render_clan_graph(ctx, clan, 'line')
            elif tag[0] == '-':
                return self.negative_error(ctx)
            else:
                tag = coc.utils.correct_tag(tag)
                if not coc.utils.is_valid_tag(tag):
                    return await self.proper_tag_error(ctx)

                try:
                    clan = await ctx.coc.get_clan(tag)
                except coc.NotFound:
                    clan = None

                try:
                    player = await ctx.coc.get_player(tag)
                except coc.NotFound:
                    player = None

                if clan and player:
                    if clan.member_count == 0:
                        await self.render_player_graph(ctx, player, 'line')
                    else:
                        await self.render_clan_graph(ctx, clan, 'line')
                elif clan is not None and player is None:
                    if clan.member_count == 0:
                        return await ctx.send("Looks like clan has 0 members. Please provide me the correct tag!")
                    await self.render_clan_graph(ctx, clan, 'line')
                elif clan is None and player is not None:
                    await self.render_player_graph(ctx, player, 'line')
                elif clan and player is None:
                    return await self.not_found_error(ctx)

    @activity.group(name='bar', invoke_without_command=True)
    async def activity_bar(self, ctx, tag=None, pos=None):
        query = "SELECT tag FROM clans WHERE user_id = $1"
        if tag is pos is None:
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.account_error(ctx)
            else:
                clan_tag = [n[0] for n in fetch][0]
            clan = await ctx.coc.get_clan(clan_tag)
            await self.render_clan_graph(ctx, clan, 'bar')
        elif tag is not pos is None:
            if tag.isdigit():
                pos = int(tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                fetch = await ctx.db.fetch(query, ctx.author.id)
                if not fetch:
                    return await self.account_error(ctx)
                try:
                    clan_tag = [n[0] for n in fetch][pos - 1]
                except IndexError:
                    return self.position_error(ctx, pos)
                clan = await ctx.coc.get_clan(clan_tag)
                await self.render_clan_graph(ctx, clan, 'bar')
            elif tag[0] == '-':
                return self.negative_error(ctx)
            else:
                tag = coc.utils.correct_tag(tag)
                if not coc.utils.is_valid_tag(tag):
                    return await self.proper_tag_error(ctx)

                try:
                    clan = await ctx.coc.get_clan(tag)
                except coc.NotFound:
                    clan = None

                try:
                    player = await ctx.coc.get_player(tag)
                except coc.NotFound:
                    player = None

                if clan and player:
                    if clan.member_count == 0:
                        await self.render_player_graph(ctx, player, 'bar')
                    else:
                        await self.render_clan_graph(ctx, clan, 'bar')
                elif clan is not None and player is None:
                    if clan.member_count == 0:
                        return await ctx.send("Looks like clan has 0 members. Please provide me the correct tag!")
                    await self.render_clan_graph(ctx, clan, 'bar')
                elif clan is None and player is not None:
                    await self.render_player_graph(ctx, player, 'bar')
                elif clan and player is None:
                    return await self.not_found_error(ctx)

    @activity_line.before_invoke
    @activity_bar.before_invoke
    async def before_test_invoke(self, ctx):
        await ctx.trigger_typing()


def setup(bot):
    bot.add_cog(Activity(bot))
