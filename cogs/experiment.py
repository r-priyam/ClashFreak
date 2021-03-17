import logging
import numpy as np
from matplotlib import pyplot as plt
import pytz
import io
import calendar
from discord.ext import commands

IST = pytz.timezone('Asia/Kolkata')

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def aa(self, ctx):
        query = await self.bot.db.fetch("SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", '#2GQ0UGV2')
        if [n[1] for n in query][0] is None:
            print('agsbas')

    # @commands.command()
    # async def test(self, ctx):
    #     clan = await self.bot.coc.get_warlog('#LVLY9CCY')
    #     embeds = []
    #     max = 25
    #     e = discord.Embed(title="", description="")
    #     embeds.append(e)
    #     for x in clan:
    #         if len(e.description.splitlines()) >= max:
    #             e = discord.Embed(title="", description="")
    #             embeds.append(e)
    #         if x.is_league_entry is True:
    #             continue
    #         else:
    #             e.description += f'{x.opponent}\n{x.result}\n'
    #     await ctx.send(embed=embeds[0])

    # @commands.command()
    # async def test(self, ctx):
    #     query_embed = await self.bot.db.fetch("""SELECT clan_name, clan_tag, guild_name, guild_id from clanmessage WHERE channel_id IS NOT NULL""")
    #     query_member_log = await self.bot.db.fetch("""SELECT clan_name, clan_tag,guild_name, guild_id from clan_member_log WHERE channel_id IS NOT NULL""")
    #     query_cg = await self.bot.db.fetch("""SELECT clan_name, clan_tag, guild_name, guild_id from clan_cg_board WHERE channel_id IS NOT NULL""")
    #     query_war = await self.bot.db.fetch("""SELECT clan_name, clan_tag, guild_name, guild_id from clan_war_feed WHERE channel_id IS NOT NULL""")
    #     query_last_online = await self.bot.db.fetch("""SELECT clan_name, clan_tag, guild_name, guild_id from clan_last_online_board WHERE channel_id IS NOT NULL""")
    #     query_donation = await self.bot.db.fetch("""SELECT clan_name, clan_tag, guild_name, guild_id from clan_donation_board WHERE channel_id IS NOT NULL""")
    #
    #     embed_tags = {n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n in query_embed}
    #     member_tags = {
    #         n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n
    #         in query_member_log}
    #     cg_tags = {
    #         n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n
    #         in query_cg}
    #     war_tags = {
    #         n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n
    #         in query_war}
    #     online_tags = {
    #         n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n
    #         in query_last_online}
    #     donation_tags = {
    #         n['clan_tag']: {'guild_name': n['guild_name'], 'guild_id': n['guild_id'], 'clan_name': n['clan_name']} for n
    #         in query_donation}
    #
    #     for x, y in embed_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)
    #     for x, y in cg_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)
    #
    #     for x, y in member_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)
    #
    #     for x, y in donation_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)
    #     for x, y in online_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)
    #     for x, y in war_tags.items():
    #         await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)
    #         ON CONFLICT DO NOTHING""", y['guild_name'], y['guild_id'], y['clan_name'], x, True)


def setup(bot):
    bot.add_cog(experiment(bot))
