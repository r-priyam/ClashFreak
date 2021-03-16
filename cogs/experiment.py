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
    #
    #     if not ctx.guild.chunked:
    #         async with ctx.typing():
    #             await ctx.guild.chunk(cache=True)
    #
    #     query_embed = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clanmessage WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     query_member_log = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_member_log WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     query_cg = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     query_war = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_war_feed WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     query_last_online = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_last_online_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     query_donation = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_donation_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
    #     total_clans = await self.bot.db.fetch("""SELECT clan_name, clan_tag from clan_ver_conf where guild_id=$1""", ctx.guild.id)
    #
    #     embed_data = {n["clan_tag"]: n["channel_id"] for n in query_embed}
    #     member_log_data = {n["clan_tag"]: n["channel_id"] for n in query_member_log}
    #     cg_data = {n["clan_tag"]: n["channel_id"] for n in query_cg}
    #     war_data = {n["clan_tag"]: n["channel_id"] for n in query_war}
    #     last_online_data = {n["clan_tag"]: n["channel_id"] for n in query_last_online}
    #     donation_data = {n["clan_tag"]: n["channel_id"] for n in query_donation}
    #     data, embed_id, member_log_id, cg_id, war_id, last_online_id, donation_id = '', '', '', '', '', '', ''
    #     for x in [n[1] for n in total_clans]:
    #
    #         embed_id = embed_data.get(x)
    #         if embed_id:
    #             embed_id = f'<#{embed_id}>'
    #         embed_id = embed_id
    #
    #         member_log_id = member_log_data.get(x)
    #         if member_log_id:
    #             member_log_id = f'<#{member_log_id}>'
    #         member_log_id = member_log_id
    #
    #         cg_id = cg_data.get(x)
    #         if cg_id:
    #             cg_id = f'<#{cg_id}>'
    #         cg_id = cg_id
    #
    #         war_id = war_data.get(x)
    #         if war_id:
    #             war_id = f'<#{war_id}>'
    #         war_id = war_id
    #
    #         last_online_id = last_online_data.get(x)
    #         if last_online_id:
    #             last_online_id = f'<#{last_online_id}>'
    #         last_online_id = last_online_id
    #
    #         donation_id = donation_data.get(x)
    #         if donation_id:
    #             donation_id = f'<#{donation_id}>'
    #         donation_id = donation_id
    #         clan = await self.bot.coc.get_clan(x)
    #         data += f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n" \
    #                 f"Clan Embed - {embed_id}\n" \
    #                 f"Clan War Feed - {war_id}\n"\
    #                 f"Clan Member Log - {member_log_id}\n" \
    #                 f"Clan Games Board - {cg_id}\n" \
    #                 f"Clan Donation Board - {donation_id}\n" \
    #                 f"Clan Last Online Board - {last_online_id}\n\n"
    #     embed = discord.Embed(title=ctx.guild.name,
    #                   description=f"Owner - {ctx.guild.owner.mention}",
    #                   colour=0x7289da,
    #                   timestamp=datetime.datetime.utcnow())
    #     embed.add_field(name='Clans Linked', value=f'{data}')
    #     embed.set_footer(text=f"Total Clans - {len([n[0] for n in total_clans])}")
    #     if ctx.guild.icon:
    #         embed.set_thumbnail(url=ctx.guild.icon_url)
    #     await ctx.send(embed=embed)

    @commands.command()
    async def test(self, ctx):
        import discord
        query = await self.bot.db.fetch("""SELECT sunday, monday, tuesday, wednesday, thursday, friday, saturday FROM clan_last_online_board
        WHERE clan_tag=$1""", "#8UQC2RVY")
        # print(([*[n[0] for n in query], *[n[1] for n in query], *[n[2] for n in query], *[n[3] for n in query],
        #                    *[n[4] for n in query], *[n[5] for n in query], *[n[6] for n in query]])
        #       )
        # y = np.array = ([*[n[0] for n in query], *[n[1] for n in query], *[n[2] for n in query], *[n[3] for n in query],
        #                    *[n[4] for n in query], *[n[5] for n in query], *[n[6] for n in query]])
        xpoints = np.array([0, 6])
        ypoints = np.array([0, 250])

        plt.title("Line graph")
        plt.xlabel("X axis")
        plt.ylabel("Y axis")
        plt.plot(x, y, color="green")
        plt.savefig("test")
        # b = io.BytesIO()
        # plt.savefig(b, format='png')
        # b.seek(0)
        # await ctx.send(file=discord.File(b, f'activity_graph.png'))
        # plt.close()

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


def setup(bot):
    bot.add_cog(experiment(bot))
