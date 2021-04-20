import logging

from discord.ext import commands

from cogs.utils.time_danny import human_timedelta

log = logging.getLogger(__name__)


class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(Experiment(bot))
