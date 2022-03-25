from __future__ import annotations

import logging
from io import BytesIO

import coc
import discord
import matplotlib.pyplot as plt
from discord.ext import commands
from matplotlib.dates import DateFormatter

from cogs.utils.converters import ActivityBarConverter, ActivityLineConverter
from core import ClashFreak

log = logging.getLogger(__name__)


class Activity(commands.Cog):
    """Activity graph related commands to generate the graphs.

    **`{prefix}activity bar`**
    Get a bar graph showing the approximate activity recorded for a clan/member.

    **`{prefix}activity line`**
    Get a line graph showing the approximate activity recorded for a clan/member.
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="\N{BAR CHART}")

    @commands.group()
    @commands.cooldown(2, 10, commands.BucketType.user)
    async def activity(self, ctx):
        """All commands related to activity"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("Activity")

    @activity.command()
    async def bar(self, ctx, *args):
        """Get a bar graph showing the approximate activity recorded for a clan/member.
        **Note**
        <:rec:783289641515089951>Clash API doesn't provide the online data. All the data reflected in graph is manually
        recorded by the bot by tracking some activities of players.
        <:rec:783289641515089951>To get the good results clan last online board should be enabled.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}activity bar`
        <:02:813801187992141824>`{prefix}activity bar #2RUYVJVU`
        <:03:813801187882172466>`{prefix}activity bar Nick_`
        <:04:813801188809375764>`{prefix}activity bar @Nick_#8044`
        <:05:813801189417156638>`{prefix}activity bar 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        graph_data = await ActivityBarConverter().convert(ctx, *args)
        x_axis, y_axis, data, time_zone = graph_data

        plt.style.use("seaborn-darkgrid")
        xi = list(range(len(x_axis)))
        colors = []
        for activity in y_axis:
            if activity < 3:
                colors.append("#DC143C")
            elif 3 <= activity <= 4:
                colors.append("#E49B0F")
            else:
                colors.append("#466b2f")
        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        ax.bar(x_axis, y_axis, color=colors, label=data.name)
        ax.legend()
        if isinstance(data, coc.Clan):
            plt.title("Last 24 Hours Activity", fontsize=18, fontweight="bold")
        elif isinstance(data, coc.Player):
            plt.title("Last 30 Days Activity", fontsize=18, fontweight="bold")

        plt.ylabel("Numbers of Activity Recorded", fontsize=12, fontweight="bold")
        plt.xticks(xi, x_axis)
        plt.gcf().autofmt_xdate()
        b = BytesIO()
        plt.savefig(b, format="png")
        b.seek(0)
        zone = (
            time_zone
            if time_zone is not None
            else "*No Timezone set. Set your Timezone using {ctx.prefix}" "timezone location to get data in your time.*"
        )
        await ctx.send(f"TimeZone - {zone}", file=discord.File(b, "activity_graph.png"))
        plt.close()

    @activity.command()
    async def line(self, ctx, *args):
        """Get a line graph showing the approximate activity recorded for a clan/member.
        **Note**
        <:rec:783289641515089951>Clash API doesn't provide the online data. All the data reflected in graph is manually
        recorded by the bot by tracking some activities of players.
        <:rec:783289641515089951>To get the good results clan last online board should be enabled.


        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}activity line`
        <:02:813801187992141824>`{prefix}activity line #2RUYVJVU`
        <:03:813801187882172466>`{prefix}activity line Nick_`
        <:04:813801188809375764>`{prefix}activity line @Nick_#8044`
        <:05:813801189417156638>`{prefix}activity line 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        graph_data = await ActivityLineConverter().convert(ctx, *args)
        x_axis, y_axis, data, time_zone = graph_data
        fig, ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        ax.plot(x_axis, y_axis, linestyle="-", linewidth=3, marker="o", label=data.name)
        ax.legend()
        plt.ylabel("Numbers of Activity Recorded", fontsize=12, fontweight="bold")
        plt.grid(True)
        plt.gcf().autofmt_xdate()
        if isinstance(data, coc.Clan):
            plt.title("Last 24 Hours Activity", fontsize=18, fontweight="bold")
            date_form = DateFormatter("%I:%M%p")
        elif isinstance(data, coc.Player):
            plt.title("Last 30 Days Activity", fontsize=18, fontweight="bold")
            date_form = DateFormatter("%d %b")
        ax.xaxis.set_major_formatter(date_form)
        b = BytesIO()
        plt.savefig(b, format="png")
        b.seek(0)
        zone = (
            time_zone
            if time_zone is not None
            else "*No Timezone set. Set your Timezone using {ctx.prefix}" "timezone location to get data in your time.*"
        )
        await ctx.send(f"TimeZone - {zone}", file=discord.File(b, "activity_graph.png"))
        plt.close()

    @activity.before_invoke
    async def before_test_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except discord.Forbidden:
            pass


async def setup(bot):
    await bot.add_cog(Activity(bot))
