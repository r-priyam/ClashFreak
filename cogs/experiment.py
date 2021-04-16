import logging
from collections import defaultdict

from discord.ext import commands

log = logging.getLogger(__name__)


class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(Experiment(bot))
