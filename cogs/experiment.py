import discord
from discord.ext import commands
import coc
import pytz
import logging
from datetime import datetime
from cogs.utils.colours import clan_embed_colour
IST = pytz.timezone('Asia/Kolkata')

role_message = 793773118068883496
url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'
error_colour = 0xb61717
fetch_data = 0x33ccff

log = logging.getLogger(__name__)


def check_perms(ctx):
    return ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_guild


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @coc.WarEvents.state()
    async def war_update(self, current_state, war):
        print(current_state)
        print(war.clan.name)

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

    @commands.command()
    async def test(self, ctx):
        clan = await self.bot.coc.get_clan('#LVLY9CCY')
        e = ""
        i = 00
        colour = await clan_embed_colour(clan.level)
        async for player in clan.get_detailed_members():
            i += 0o1
            name = player.name
            attack_win = player.attack_wins
            defense_win = player.defense_wins
            e += f'{i:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n'
        embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```', colour=colour, timestamp=datetime.utcnow())
        embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
        embed.set_footer(icon_url=self.bot.user.avatar_url, text="Last Updated")
        await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(experiment(bot))
