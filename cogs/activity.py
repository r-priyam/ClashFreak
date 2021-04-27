import logging
import time
from io import BytesIO

import coc
import discord
import pytz
from PIL import Image
from discord.ext import commands
from quickchart import QuickChart

from cogs.utils.custom_error import DatabaseError, ZeroPositionError, WrongPositionError, NegativeError, WrongTagError, \
    NotFoundError, DetailsNotFoundError, InvalidArgumentError
from cogs.utils.error_handler import custom_error_handler

log = logging.getLogger(__name__)


# noinspection DuplicatedCode
class Activity(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, DatabaseError):
            embed = ctx.error_helper.error_embed(
                description=f"No Clan is Linked to your profile or to this channel. To link one "
                            f"please do `{ctx.prefix}add clan #ClanTag` for Profile and `{ctx.prefix}"
                            f"link #ClanTag` for channel.\n To look for an individual clan run "
                            f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, ZeroPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No clan is linked at the position you have provided to your profile. "
                            f"Run `{ctx.prefix}userinfo` to check the position of linked clans. "
                            f"To link a new clan use `{ctx.prefix}add clan #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, NegativeError):
            embed = ctx.error_helper.error_embed(
                description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongTagError):
            embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, NotFoundError):
            embed = ctx.error_helper.error_embed(
                description="Can't find any Clan or Player for the provided tag. Please check your Tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, DetailsNotFoundError):
            embed = ctx.error_helper.error_embed(description="Can't find any Clan linked for the user in my database..")
            await ctx.send(embed=embed)
        elif isinstance(error, InvalidArgumentError):
            embed = ctx.error_helper.error_embed(description="Looks like an invalid argument!")
            await ctx.send(embed=embed)
        elif isinstance(error, commands.BotMissingPermissions):
            embed = ctx.error_helper.error_embed(description=str(error))
            await ctx.send(embed=embed)
        elif isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(f"**{str(error)}**")
        elif isinstance(error, coc.HTTPException):
            return await ctx.send(f"COC API returned {error.message}. "
                                  f"If this continues then please join the support server!")
        else:
            await custom_error_handler(ctx, error)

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
            embed = ctx.error_helper.error_embed(
                description="Clan activity hasn't been tracked as No **Last Online Board** is running "
                            "or was Enabled in past for the given Clan Tag!")
            return await ctx.send(embed=embed)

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
        with Image.open(BytesIO(qc.get_bytes())) as activity_image:
            output_buffer = BytesIO()
            activity_image.save(output_buffer, "png")
            output_buffer.seek(0)
        if fetch_user:
            await ctx.send(f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\nTimeZone - '
                           f'{[n[0] for n in fetch_user][0]}',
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
            embed = ctx.error_helper.error_embed(
                description="**Not Enough Data Available!**\n**Looks like this player wasn't "
                            "tracked in the last 6 days!**")
            return await ctx.send(embed=embed)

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
            await ctx.send(
                f'**Generated in: {(time.perf_counter() - start) * 1000:.2f}ms**\nTimeZone - {[n[0] for n in fetch_user][0]}',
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

    @staticmethod
    async def user_clan(ctx, clan_tag=None, position=None):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)

        query_channel = """SELECT clan_tag FROM channel_link WHERE channel_id = $1"""
        fetch_channel = await ctx.bot.db.fetch(query_channel, ctx.channel.id)
        if clan_tag is position is None:
            if not fetch_channel:
                if not fetch:
                    raise DatabaseError()
                else:
                    clan_tag = [n[0] for n in fetch][0]
            else:
                clan_tag = [n[0] for n in fetch_channel][0]
            clan = await ctx.coc.get_clan(clan_tag)
            return clan, None
        elif clan_tag is not position is None:
            if clan_tag.isdigit() and len(str(clan_tag)) < 3:
                if int(clan_tag) == 0:
                    raise ZeroPositionError()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise WrongPositionError()
                clan = await ctx.coc.get_clan(clan_tag)
                return clan, None
            elif clan_tag.isdigit() and len(str(clan_tag)) > 13:
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(clan_tag))
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                clan = await ctx.coc.get_clan(clan_tag)
                return clan, None
            elif clan_tag.startswith('<@') and clan_tag.endswith('>'):
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]))
                except ValueError:
                    raise InvalidArgumentError()
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                clan = await ctx.coc.get_clan(clan_tag)
                return clan, None
            elif clan_tag[0] == '-':
                raise NegativeError()
            else:
                tag = coc.utils.correct_tag(clan_tag)
                if not coc.utils.is_valid_tag(tag):
                    raise WrongTagError()
                try:
                    clan = await ctx.coc.get_clan(tag)
                except coc.NotFound:
                    clan = None
                try:
                    player = await ctx.coc.get_player(tag)
                except coc.NotFound:
                    player = None
                return clan, player
        else:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]) if clan_tag.startswith('<@') else int(clan_tag))
            except ValueError:
                raise InvalidArgumentError()
            if not fetch:
                raise DetailsNotFoundError()
            else:
                try:
                    clan_tag = [n[0] for n in fetch][int(position) - 1]
                except IndexError:
                    raise DetailsNotFoundError()
            clan = await ctx.coc.get_clan(clan_tag)
            return clan, None

    @activity.group(name='line', invoke_without_command=True)
    async def activity_line(self, ctx, tag=None, position=None):
        data = await self.user_clan(ctx, tag, position)
        clan, player = data
        if clan and player:
            if clan.member_count == 0:
                await self.render_player_graph(ctx, player, 'line')
            else:
                await self.render_clan_graph(ctx, clan, 'line')
        elif clan is not None and player is None:
            if clan.member_count == 0:
                embed = ctx.error_helper.error_embed(
                    description="Looks like clan has 0 members. Please provide me the correct tag!")
                return await ctx.send(embed=embed)
            await self.render_clan_graph(ctx, clan, 'line')
        elif clan is None and player is not None:
            await self.render_player_graph(ctx, player, 'line')
        elif clan and player is None:
            return NotFoundError()

    @activity.group(name='bar', invoke_without_command=True)
    async def activity_bar(self, ctx, tag=None, position=None):
        data = await self.user_clan(ctx, tag, position)
        clan, player = data
        if clan and player:
            if clan.member_count == 0:
                await self.render_player_graph(ctx, player, 'bar')
            else:
                await self.render_clan_graph(ctx, clan, 'bar')
        elif clan is not None and player is None:
            if clan.member_count == 0:
                embed = ctx.error_helper.error_embed(
                    description="Looks like clan has 0 members. Please provide me the correct tag!")
                return await ctx.send(embed=embed)
            await self.render_clan_graph(ctx, clan, 'bar')
        elif clan is None and player is not None:
            await self.render_player_graph(ctx, player, 'bar')
        elif clan and player is None:
            return NotFoundError()

    @activity_line.before_invoke
    @activity_bar.before_invoke
    async def before_test_invoke(self, ctx):
        await ctx.trigger_typing()


def setup(bot):
    bot.add_cog(Activity(bot))
