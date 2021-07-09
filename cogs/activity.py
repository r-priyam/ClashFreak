import logging
from io import BytesIO

import coc
import discord
import matplotlib.pyplot as plt
from discord.ext import commands
from matplotlib.dates import DateFormatter

from cogs.utils.converters import ActivityBarConverter, ActivityLineConverter

log = logging.getLogger(__name__)


class Activity(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group()
    @commands.cooldown(2, 10, commands.BucketType.user)
    async def activity(self, ctx):
        """All commands related to activity"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('Activity')

    @activity.command()
    async def bar(self, ctx, *args):
        graph_data = await ActivityBarConverter().convert(ctx, *args)
        x_axis, y_axis, data, time_zone = graph_data

        plt.style.use('seaborn-darkgrid')
        xi = list(range(len(x_axis)))
        colors = []
        for activity in y_axis:
            if activity < 3:
                colors.append('#DC143C')
            elif 3 <= activity <= 4:
                colors.append('#E49B0F')
            else:
                colors.append('#466b2f')
        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        ax.bar(x_axis, y_axis, color=colors, label=data.name)
        ax.legend()
        if isinstance(data, coc.Clan):
            plt.title('Last 24 Hours Activity', fontsize=18, fontweight='bold')
        elif isinstance(data, coc.Player):
            plt.title('Last 30 Days Activity', fontsize=18, fontweight='bold')

        plt.ylabel('Numbers of Activity Recorded', fontsize=12, fontweight='bold')
        plt.xticks(xi, x_axis)
        plt.gcf().autofmt_xdate()
        b = BytesIO()
        plt.savefig(b, format='png')
        b.seek(0)
        zone = time_zone if time_zone is not None else '*No Timezone set. Set your Timezone using {ctx.prefix}' \
            'timezone location to get data in your time.*'
        await ctx.send(f'TimeZone - {zone}', file=discord.File(b, 'activity_graph.png'))
        plt.close()

    @activity.command()
    async def line(self, ctx, *args):
        graph_data = await ActivityLineConverter().convert(ctx, *args)
        x_axis, y_axis, data, time_zone = graph_data
        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        ax.plot(x_axis, y_axis, linestyle='-', linewidth=3, marker='o', label=data.name)
        ax.legend()
        plt.ylabel('Numbers of Activity Recorded', fontsize=12, fontweight='bold')
        plt.grid(True)
        plt.gcf().autofmt_xdate()
        if isinstance(data, coc.Clan):
            plt.title('Last 24 Hours Activity', fontsize=18, fontweight='bold')
            date_form = DateFormatter("%I:%M%p")
        elif isinstance(data, coc.Player):
            plt.title('Last 30 Days Activity', fontsize=18, fontweight='bold')
            date_form = DateFormatter("%d %b")
        ax.xaxis.set_major_formatter(date_form)
        b = BytesIO()
        plt.savefig(b, format='png')
        b.seek(0)
        zone = time_zone if time_zone is not None else '*No Timezone set. Set your Timezone using {ctx.prefix}' \
            'timezone location to get data in your time.*'
        await ctx.send(f'TimeZone - {zone}', file=discord.File(b, 'activity_graph.png'))
        plt.close()

    @activity.before_invoke
    async def before_test_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except discord.Forbidden:
            pass


def setup(bot):
    bot.add_cog(Activity(bot))
