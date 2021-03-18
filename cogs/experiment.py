import logging
import coc
from discord.ext import commands

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def aa(self, ctx):
        query = await self.bot.db.fetch("SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", '#2GQ0UGV2')
        if [n[1] for n in query][0] is None:
            print('agsbas')


def setup(bot):
    bot.add_cog(experiment(bot))
