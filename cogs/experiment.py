import logging

from discord.ext import commands
from fpdf import FPDF

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(experiment(bot))
