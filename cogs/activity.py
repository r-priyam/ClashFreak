from io import BytesIO
import logging

import discord
from discord.ext import commands
import matplotlib.pyplot as plt
import pytz

log = logging.getLogger(__name__)


class Activity(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    def change_time_to_offset(time_zone, times, change_type):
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

    async def render_clan_graph(self, ctx, clan):
        if clan.tag not in self.bot.last_online_tags:
            raise commands.BadArgument("Clan activity hasn't been tracked as No **Last Online Board** is running "
                                       "or was Enabled in past for the given Clan Tag!")

        query = """SELECT DATE_TRUNC('hour', recorded_at)::timestamptz, COUNT(DISTINCT player_tag) AS activity_rec FROM
                   clan_activity_tracker WHERE clan_tag = $1 AND recorded_at >= now() - INTERVAL '24 HOURS' GROUP BY 1
                """
        fetch = await ctx.db.fetch(query, clan.tag)

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetch(query_user, ctx.author.id)

        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_date = """SELECT date_trunc('hour', dd)::timestamptz FROM generate_series ( now() - INTERVAL '24 HOURS',
                      now(), '1 hour'::interval) dd"""
        date_fetch = await ctx.db.fetch(query_date)
        try:
            user_zone = [n[0] for n in fetch_user][0]
        except IndexError:
            user_zone = None

        value = []
        for date in [n[0] for n in date_fetch]:
            value.append(activity_data.get(date, 0))

        x = self.change_time_to_offset(user_zone, [n[0] for n in date_fetch], 'clan')
        y = value
        plt.style.use('seaborn-darkgrid')
        xi = list(range(len(x)))
        colors = []
        for activity in y:
            if activity < 3:
                colors.append('#DC143C')
            elif 3 <= activity <= 4:
                colors.append('#E49B0F')
            else:
                colors.append('#466b2f')

        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True, label=clan.name)
        ax.bar(x, y, color=colors)
        ax.legend()
        plt.ylabel('Numbers of Activity Recorded', fontsize=12)
        plt.xticks(xi, x)
        plt.gcf().autofmt_xdate()
        plt.title('Last 24 Hours Activity', fontsize=18)
        b = BytesIO()
        plt.savefig(b, format='png')
        b.seek(0)
        if fetch_user:
            await ctx.send(f'TimeZone - {[n[0] for n in fetch_user][0]}', file=discord.File(b, 'activity_graph.png'))
        else:
            await ctx.send(f'*No Timezone set. Set your Timezone using {ctx.prefix}timezone location to get data in '
                           'your time.*', file=discord.File(b, 'activity_graph.png'))
        plt.close()

    async def render_player_graph(self, ctx, player):
        query = """SELECT DATE_TRUNC('day', recorded_at)::timestamptz, COUNT(player_tag) AS activity_rec FROM
        clan_activity_tracker WHERE player_tag = $1 AND recorded_at >= now() - INTERVAL '30 DAYS' GROUP BY 1"""
        fetch = await ctx.db.fetch(query, player.tag)

        if len([n[1] for n in fetch]) == 0:
            embed = ctx.error_helper.error_embed(description="**Not Enough Data Available!**")
            return await ctx.send(embed=embed)

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetch(query_user, ctx.author.id)

        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_date = """SELECT date_trunc('day', dd)::timestamptz FROM generate_series (now() - INTERVAL '30 DAYS',
                        now(), '1 day'::interval) dd"""
        date_fetch = await ctx.db.fetch(query_date)
        try:
            user_zone = [n[0] for n in fetch_user][0]
        except IndexError:
            user_zone = None

        value = []
        for date in [n[0] for n in date_fetch]:
            value.append(activity_data.get(date, 0))

        x = self.change_time_to_offset(user_zone, [n[0] for n in date_fetch], 'player')
        y = value
        plt.style.use('seaborn-darkgrid')
        xi = list(range(len(x)))
        colors = []
        for activity in y:
            if activity < 3:
                colors.append('#DC143C')
            elif 3 <= activity <= 4:
                colors.append('#E49B0F')
            else:
                colors.append('#466b2f')

        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        ax.bar(x, y, color=colors, label=player.name)
        ax.legend()
        plt.ylabel('Numbers of Activity Recorded', fontsize=12)
        plt.xticks(xi, x)
        plt.gcf().autofmt_xdate()
        plt.title('Last 30 Days Activity', fontsize=18)
        b = BytesIO()
        plt.savefig(b, format='png')
        b.seek(0)
        if fetch_user:
            await ctx.send(f'TimeZone - {[n[0] for n in fetch_user][0]}', file=discord.File(b, 'activity_graph.png'))
        else:
            await ctx.send(f'*No Timezone set. Set your Timezone using {ctx.prefix}timezone location to get data in '
                           'your time.*', file=discord.File(b, 'activity_graph.png'))
        plt.close()

    @commands.group(invoke_without_command=True)
    @commands.cooldown(2, 10, commands.BucketType.user)
    async def activity(self, ctx):
        await ctx.send(f"Please specify what you need.\n**Format**\n• {ctx.prefix}activity bar #ClanTag\n"
                       f"• {ctx.prefix}activity bar #PlayerTag\n• {ctx.prefix}activity line #ClanTag\n"
                       f"• {ctx.prefix}activity line #PlayerTag")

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
            return custom_error.NotFoundError()

    @activity_bar.before_invoke
    async def before_test_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return


def setup(bot):
    bot.add_cog(Activity(bot))
