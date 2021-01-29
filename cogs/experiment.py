import discord
from discord.ext import commands
import coc
import pytz
import logging
import asyncio
IST = pytz.timezone('Asia/Kolkata')

log = logging.getLogger(__name__)


def check_perms(ctx):
    return ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_guild


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.coc_events.add_war_updates("#2PQUJR9RR", "#2LPUVUYLY")
        self.bot.coc_events.add_events(self.war_update)

    @coc.WarEvents.state()
    async def war_update(self, current_state, war):
        print(current_state)
        print(war.clan.name, war.clan.tag)

    @commands.command(pass_context=True)
    async def nick(self, ctx, member: discord.Member, nick: str):
        await member.edit(nick=nick)
        await ctx.send(f'Nickname was changed for {member.mention} ')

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
    # async def test(self):
    #     query_lastonline = await self.bot.db.fetch(
    #         """SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
    #     tags = [n[0] for n in query_lastonline]
    #     for x in tags:
    #         clan = await self.bot.coc_last_online.get_clan(x)
    #         async for member in clan.get_detailed_members():
    #             player_check = await self.bot.db.fetch("SELECT player_name FROM last_online_data WHERE player_tag=$1",
    #                                                    member.tag)
    #             if not player_check:
    #                 await self.bot.db.execute(
    #                     "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)"
    #                     "VALUES ($1, $2, $3, $4, $5)", clan.name, clan.tag, member.name, member.tag, None)
    #             else:
    #                 query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"
    #                 await self.bot.db.execute(query_update, clan.name, clan.tag, member.tag)
    #     print('Clan Members checked Successfully!')

    @commands.command()
    async def test(self, ctx):
        a = [1, 2, 3, 4, 5, 6, 7, 8]
        for x in a:
            print(x)
            await asyncio.sleep(1)


def setup(bot):
    bot.add_cog(experiment(bot))
