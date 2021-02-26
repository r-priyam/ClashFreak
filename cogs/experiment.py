import discord
from discord.ext import commands
import pytz
import datetime
import logging
from cogs.utils.emojis import blue_numbers
IST = pytz.timezone('Asia/Kolkata')

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def test(self, ctx):

        if not ctx.guild.chunked:
            async with ctx.typing():
                await ctx.guild.chunk(cache=True)

        query_embed = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clanmessage WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        query_member_log = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_member_log WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        query_cg = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        query_war = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_war_feed WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        query_last_online = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_last_online_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        query_donation = await self.bot.db.fetch("""SELECT clan_name, clan_tag, channel_id from clan_donation_board WHERE channel_id IS NOT NULL AND guild_id=$1""", ctx.guild.id)
        total_clans = await self.bot.db.fetch("""SELECT clan_name, clan_tag from clan_ver_conf where guild_id=$1""", ctx.guild.id)

        embed = discord.Embed(title=ctx.guild.name,
                      description=f"Owner - {ctx.guild.owner}",
                      colour=0x7289da,
                      timestamp=datetime.datetime.utcnow())
        embed.set_footer(text=f"Requested By - {ctx.author}", icon_url=self.bot.user.avatar_url)
        embed.add_field(name='Automations running', value=f"**Clan Embed**: {blue_numbers[len([n[0] for n in query_embed])]}\n"
                                                          f"**Clan War Feed**: {blue_numbers[len([n[0] for n in query_war])]}\n"
                                                          f"**Clan Member Log**: {blue_numbers[len([n[0] for n in query_member_log])]}\n"
                                                          f"**Clan Games Board**: {blue_numbers[len([n[0] for n in query_cg])]}\n"
                                                          f"**Clan Donation Board**: {blue_numbers[len([n[0] for n in query_donation])]}\n"
                                                          f"**Clan Last Online Board**: {blue_numbers[len([n[0] for n in query_last_online])]}\n")
        if ctx.guild.icon:
            embed.set_thumbnail(url=ctx.guild.icon_url)
        await ctx.send(embed=embed)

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
