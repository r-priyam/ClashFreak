import logging

from discord.ext import commands

log = logging.getLogger(__name__)


class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def abc(self, ctx):
        clan = await ctx.coc.get_clan("#LVLY9CCY")
        async for member in clan.get_detailed_members():
            for troop in member.troops:
                if troop.is_active:
                    print(troop.name)


def setup(bot):
    bot.add_cog(Experiment(bot))
