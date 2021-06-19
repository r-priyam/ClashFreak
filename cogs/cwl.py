import asyncio
import random
from datetime import datetime

import coc
import discord
from coc import utils
from discord.ext import commands
from openpyxl import Workbook
from openpyxl.styles import Alignment, PatternFill, Border, Side
from openpyxl.styles import Font

from cogs.utils import emojis
from cogs.utils.clan_war_league import cwl_attacks, war_rounds, cwl_war_test, cwl_preparation_test, cwl_war_last_test
from cogs.utils.colours import clan_embed_colour
from cogs.utils.custom_error import DatabaseError, WrongPositionError, WrongTagError, ZeroPositionError, NegativeError, \
    NotFoundError, NotInCWLError, PrivateWarLogError
from cogs.utils.emojis import town_hall_emojis, blue_numbers, red_numbers
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.time_danny import human_timedelta

error_colour = 0xff3333
fetch_data = 0x33ccff


async def home_clan(war):
    player_clan = ""
    players = await war.get_detailed_members().flatten()
    for idx, player in enumerate(players):
        player_clan += f'{idx + 1:<3}{player.town_hall:<3}{player.name}\n'
    return player_clan


async def opponent_clan(war):
    war_opponent_clan = ""
    players = await war.get_detailed_members().flatten()
    for idx, player in enumerate(players):
        war_opponent_clan += f'{idx + 1:<3}{player.town_hall:<3}{player.name}\n'
    return war_opponent_clan


async def war_players(clan, opponent, cwl_round):
    colour = await clan_embed_colour(clan.level)
    e = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    home_clan_members = await home_clan(clan)
    e.add_field(name=f'{clan} members', value=f'```#  TH In Game Name\n{home_clan_members}```', inline=False)
    opponent_clan_members = await home_clan(opponent)
    e.add_field(name=f'{opponent} members', value=f'```#  TH In Game Name\n{opponent_clan_members}```', inline=False)
    e.set_author(name=clan, icon_url=clan.badge.url)
    e.set_footer(text=cwl_round)
    return e


async def round_check(clan_tags, opponent_tag):
    if len(clan_tags) == 1:
        return 1
    return clan_tags.index(opponent_tag) + 1


# noinspection PyBroadException
class ClanWarLeague(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, DatabaseError):
            embed = ctx.error_helper.error_embed(
                description=f"No Clan is Linked to your profile. To link one please do "
                f"`{ctx.prefix}add clan #ClanTag`.\n To look for an individual clan run "
                f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No clan is linked at the position you have provided to your profile. Run `{ctx.prefix}userinfo` to check the "
                            f"position of linked clans. To link a new clan use `{ctx.prefix}add clan #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, NotInCWLError):
            embed = ctx.error_helper.error_embed(
                description="Looks like Clan is currently not in CWL.")
            await ctx.send(embed=embed)
        elif isinstance(error, PrivateWarLogError):
            embed = ctx.error_helper.error_embed(
                description="Looks like Clan war log is Private or Clan is currently not in CWL")
            await ctx.send(embed=embed)
        else:
            await custom_error_handler(ctx, error)

    @commands.group(name="cwl")
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def cwl(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title="Commands available for cwl\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}cwl war ClanTag     `\n"
                                          f"• `{ctx.prefix}cwl squad ClanTag   `\n"
                                          f"• `{ctx.prefix}cwl stars ClanTag   `\n"
                                          f"• `{ctx.prefix}cwl ranks ClanTag   `\n"
                                          f"• `{ctx.prefix}cwl roster ClanTag  `\n"
                                          f"• `{ctx.prefix}cwl rounds ClanTag  `\n"
                                          f"• `{ctx.prefix}cwl players ClanTag `\n"
                                          f"• `{ctx.prefix}cwl export ClanTag  `\n"
                                          f"• `{ctx.prefix}cwl attacks ClanTag `\n\n"
                                          f"Please run **{ctx.prefix}help cwl** for more help.\n"
                                          f"**If you have linked any account to __Bot__ then you can\nalso use Number Shortcuts.**\n"
                                          f"Run **{ctx.prefix}help db** for detailed help.",
                              color=0x1faaea)
            e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
            await ctx.send(embed=e)

    @cwl.before_invoke
    async def before_activity(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return

    @staticmethod
    async def user_clan_war(ctx, clan_tag, position):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if clan_tag is position is None:
            if not fetch:
                raise DatabaseError()
            clan_tag = [n[0] for n in fetch][0]
            try:
                war = await ctx.coc.get_current_war(clan_tag)
            except coc.NotFound:
                raise NotFoundError()
            except coc.PrivateWarLog:
                raise PrivateWarLogError()
            if war is None:
                cwl_round = coc.WarRound.current_preparation
            else:
                cwl_round = coc.WarRound.current_war
            war = await ctx.coc.get_current_war(clan_tag, cwl_round=cwl_round)
            if not war.is_cwl:
                raise NotInCWLError()
            war_tags = [tags for elem in war.league_group.rounds for tags in elem]
            clan_tags = []
            async for war_opponent in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                clan_tags.append(war_opponent.opponent.tag)
            cwl_round_number = await round_check(clan_tags, war.opponent.tag)
            if cwl_round_number == 6 and war.state == 'warEnded':
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            war_tags = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            query = """INSERT INTO war_tags (clan_tag, war_tags) VALUES ($1, $2) ON CONFLICT(clan_tag) DO UPDATE SET
                                        war_tags = excluded.war_tags"""
            await ctx.db.execute(query, clan_tag, war_tags)
            return war, clan_tags, war_tags
        elif clan_tag is not position is None:
            if clan_tag.isdigit():
                if int(clan_tag) == 0:
                    raise ZeroPositionError()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise WrongPositionError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                if war is None:
                    cwl_round = coc.WarRound.current_preparation
                else:
                    cwl_round = coc.WarRound.current_war
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=cwl_round)
                if not war.is_cwl:
                    raise NotInCWLError()
                war_tags = [tags for elem in war.league_group.rounds for tags in elem]
                clan_tags = []
                async for war_opponent in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                    clan_tags.append(war_opponent.opponent.tag)
                cwl_round_number = await round_check(clan_tags, war.opponent.tag)
                if cwl_round_number == 6 and war.state == 'warEnded':
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                war_tags = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                    clan_tags.append(x.opponent.tag)
                query = """INSERT INTO war_tags (clan_tag, war_tags) VALUES ($1, $2) ON CONFLICT(clan_tag) DO UPDATE SET
                                            war_tags = excluded.war_tags"""
                await ctx.db.execute(query, clan_tag, war_tags)
                return war, clan_tags, war_tags
            elif clan_tag[0] == '-':
                raise NegativeError()
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    raise WrongTagError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                if war is None:
                    cwl_round = coc.WarRound.current_preparation
                else:
                    cwl_round = coc.WarRound.current_war
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=cwl_round)
                if not war.is_cwl:
                    raise NotInCWLError
                war_tags = [tags for elem in war.league_group.rounds for tags in elem]
                clan_tags = []
                async for war_opponent in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                    clan_tags.append(war_opponent.opponent.tag)
                cwl_round_number = await round_check(clan_tags, war.opponent.tag)
                if cwl_round_number == 6 and war.state == 'warEnded':
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                war_tags = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in ctx.coc.get_league_wars(war_tags=war_tags, clan_tag=clan_tag):
                    clan_tags.append(x.opponent.tag)
                query = """INSERT INTO war_tags (clan_tag, war_tags) VALUES ($1, $2) ON CONFLICT(clan_tag) DO UPDATE SET
                                            war_tags = excluded.war_tags"""
                await ctx.db.execute(query, clan_tag, war_tags)
                return war, clan_tags, war_tags

    async def say_squad(self, ctx, war, clan_tag):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        for clan in war.league_group.clans:
            if clan.tag == clan_tag:
                embeds = []
                max_entries = 35
                e = discord.Embed(title="", description="<:join:787300698030342185> `In Game Name     Tag        `\n")
                embeds.append(e)
                for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                    colour = await clan_embed_colour(clan.level)
                    if len(e.description.splitlines()) >= max_entries:
                        e = discord.Embed(title="",
                                          description="<:join:787300698030342185> `In Game Name     Tag        `\n")
                        embeds.append(e)
                    e.description += f'{town_hall_emojis[x.town_hall]:<3} `{x.name:<16} {x.tag:<11}`\n'
                    e.colour = colour
                    e.set_author(name=f"{clan.name} - {clan_tag}", url=clan.share_link, icon_url=clan.badge.url)
                    e.timestamp = datetime.utcnow()
                    e.set_footer(text=f"War Against {war.opponent.name}", icon_url=self.bot.user.avatar_url)
                try:
                    await message.edit(embed=embeds[0])
                    await ctx.send(embed=embeds[1])
                except IndexError:
                    return

    @cwl.command()
    async def squad(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.say_squad(ctx, war, war.clan.tag)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    async def cwl_war(self, ctx, war, clan_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        clan_composition = {}
        for member in sorted(war.clan.members, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in clan_composition:
                clan_composition[member.town_hall] = 0
            clan_composition[member.town_hall] += 1

        opponent_composition = {}
        for member in sorted(war.opponent.members, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in opponent_composition:
                opponent_composition[member.town_hall] = 0
            opponent_composition[member.town_hall] += 1

        clan_compo = ""
        for town_hall, count in clan_composition.items():
            town_hall_emoji = town_hall_emojis[town_hall]
            numbers_emoji = blue_numbers[count]
            clan_compo += f"{town_hall_emoji} {numbers_emoji} "

        opponent_compo = ""
        for town_hall, count in opponent_composition.items():
            town_hall_emoji = town_hall_emojis[town_hall]
            numbers_emoji = red_numbers[count]
            opponent_compo += f"{town_hall_emoji} {numbers_emoji} "

        cwl_round_number = await war_rounds(clan_tags, war.opponent.tag)

        if war.state == 'preparation':
            e = discord.Embed(colour=0xFF6600, timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Against:", value=f'`{war.opponent.name}[{war.opponent.tag}]`', inline=False)
            e.add_field(name="War State:", value=f"Preparation Day\n"
                                                 f"<:members:782883609036062740> **{war.team_size} vs {war.team_size}**\n"
                                                 f":clock1: {human_timedelta(war.start_time.time, brief=True)} for Battle day",
                        inline=False)
            e.add_field(name="Clans Rosters",
                        value=f"**{war.clan.name}**\n{clan_compo}\n\n**{war.opponent.name}**\n{opponent_compo}",
                        inline=False)
            e.set_footer(text=f"{cwl_round_number}")
            await message.edit(embed=e)
        elif war.state == 'inWar':
            war_clan_destruction = f"{war.clan.destruction:.2f}"
            war_oppo_destruction = f"{war.opponent.destruction:.2f}"
            size = f"{war.team_size} vs {war.team_size}"
            time = f'Ends in {human_timedelta(war.end_time.time, brief=True)}'

            e = discord.Embed(title="", timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Against", value=f"{war.opponent.name} - {war.opponent.tag}\n\n"
                                                  f"<:war:782890877000876073> `Battle Day          `\n<:members:782883609036062740> `{size:20}`\n"
                                                  f":clock1: `{time:20}`", inline=False)
            e.add_field(name="War Stats",
                        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                              f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
                              f"`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                        inline=False)
            e.add_field(name="Clans Rosters",
                        value=f"**{war.clan.name}**\n{clan_compo}\n\n**{war.opponent.name}**\n{opponent_compo}",
                        inline=False)
            if war.status == 'winning':
                e.colour = ctx.green
                e.set_footer(text=f"Winning War {cwl_round_number}", icon_url=self.bot.user.avatar_url)
            elif war.status == 'tied':
                e.colour = 0xFF6600
                e.set_footer(text=f"War Tied {cwl_round_number}", icon_url=self.bot.user.avatar_url)
            elif war.status == 'losing':
                e.colour = ctx.red
                e.set_footer(text=f"Losing War {cwl_round_number}", icon_url=self.bot.user.avatar_url)
            await message.edit(embed=e)
        elif war.state == 'warEnded':
            size = f"{war.team_size} vs {war.team_size}"
            time = f'{human_timedelta(war.end_time.time, suffix=False)} ago'
            war_clan_destruction = f"{war.clan.destruction:.2f}"
            war_oppo_destruction = f"{war.opponent.destruction:.2f}"
            e = discord.Embed(title="", timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Ended Against", value=f"{war.opponent.name}({war.opponent.tag})\n\n"
                                                        f"<:members:782883609036062740> {size}\n"
                                                        f":clock1: {time:<29}", inline=False)
            e.add_field(name="War Stats",
                        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                              f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                              f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                        inline=False)
            e.add_field(name="Rosters",
                        value=f"**{war.clan.name}**\n{clan_compo}\n\n**{war.opponent.name}**\n{opponent_compo}",
                        inline=False)

            if war.status == 'lost':
                e.set_footer(text=f"War Lost {cwl_round_number}", icon_url=self.bot.user.avatar_url)
                e.colour = ctx.red
            elif war.status == 'tie':
                e.set_footer(text=f"War Tied {cwl_round_number}", icon_url=self.bot.user.avatar_url)
                e.colour = 0xFF6600
            elif war.status == 'won':
                e.set_footer(text=f"War Won {cwl_round_number}", icon_url=self.bot.user.avatar_url)
                e.colour = ctx.green
            await message.edit(embed=e)

    @cwl.command()
    async def war(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.cwl_war(ctx, war, clan_tags)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    async def cwl_attacks_helper(self, ctx, war, clan_tags, war_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        msg = await ctx.send(embed=embed)
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        async for x in self.bot.coc.get_league_wars(war_tags=war_tags, clan_tag=war.clan.tag):
            if len(war.league_group.rounds) == 1:
                if x.opponent.tag == clan_tags[0]:
                    b = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                          x.end_time.time)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=b)
            elif len(war.league_group.rounds) == 2:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_1)
                    await msg.add_reaction("1️⃣")
                    await msg.add_reaction("2️⃣")
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 3:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_2)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            if len(war.league_group.rounds) == 4:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                    await asyncio.sleep(1)
                    await msg.edit(embed=clan_round_3)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 5:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_4)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 6:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[5]:
                    clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_5)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣",
                                                                         "6️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 7:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                     x.end_time.time)
                elif x.opponent.tag == clan_tags[5]:
                    if x.state == "preparation":
                        clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                    elif x.state == "inWar":
                        clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                    else:
                        clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                elif x.opponent.tag == clan_tags[6]:
                    if x.state == "preparation":
                        clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                    elif x.state == "inWar":
                        clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                    else:
                        clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent,
                                                         x.start_time.time, x.end_time.time)
                    await asyncio.sleep(0.5)
                    if war.opponent.tag == clan_tags[6]:
                        await msg.edit(embed=clan_round_7)
                    else:
                        await msg.edit(embed=clan_round_6)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣",
                                                                         "6️⃣", "7️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "7️⃣":
                                await msg.edit(embed=clan_round_7)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break

    @cwl.command()
    async def attacks(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.cwl_attacks_helper(ctx, war, clan_tags, war_tags)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    @staticmethod
    async def user_clan_group(ctx, clan_tag=None, position=None):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if clan_tag is position is None:
            if not fetch:
                raise DatabaseError()
            try:
                clan = await ctx.coc.get_clan([n[0] for n in fetch][0])
            except coc.NotFound:
                raise NotFoundError()
            try:
                group = await ctx.coc.get_league_group([n[0] for n in fetch][0])
            except coc.NotFound:
                raise NotInCWLError()
            return clan, group
        elif clan_tag is not position is None:
            if clan_tag.isdigit():
                if int(clan_tag) == 0:
                    raise ZeroPositionError()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise WrongPositionError()
                try:
                    clan = await ctx.coc.get_clan(clan_tag)
                except coc.NotFound:
                    raise NotFoundError()
                try:
                    group = await ctx.coc.get_league_group(clan_tag)
                except coc.NotFound:
                    raise NotInCWLError()
                return clan, group
            elif clan_tag[0] == '-':
                raise NegativeError()
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    raise WrongTagError()
                try:
                    clan = await ctx.coc.get_clan(clan_tag)
                except coc.NotFound:
                    raise NotFoundError()
                try:
                    group = await ctx.coc.get_league_group(clan_tag)
                except coc.NotFound:
                    raise NotInCWLError()
                return clan, group

    async def cwl_total_stars(self, ctx, group, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        players = {}
        players_dest = {}
        players_att = {}
        players_star = {}
        async for war in group.get_wars_for_clan(clan.tag):
            for member in war.clan.members:
                try:
                    players[member.tag] += member.star_count
                except KeyError:
                    players[member.tag] = member.star_count

            for member in war.clan.members:
                for x in member.attacks:
                    try:
                        players_dest[member.tag] += x.destruction
                    except KeyError:
                        players_dest[member.tag] = x.destruction

            for member in war.clan.members:
                count = 0
                for x in member.attacks:
                    try:
                        players_star[x.attacker_tag] += count + 1
                    except KeyError:
                        players_star[x.attacker_tag] = count + 1

            for member in war.clan.members:
                count = 0
                try:
                    players_att[member.tag] += count + 1
                except KeyError:
                    players_att[member.tag] = count + 1

        sorted_tuples = sorted(players.items(), key=lambda item: item[1], reverse=True)
        sorted_dict = {k: v for k, v in sorted_tuples}
        player_name = ""
        for idx, (i, j) in enumerate(sorted_dict.items()):
            for k, l in players_dest.items():
                for m, n in players_att.items():
                    for o, p in players_star.items():
                        if k == i and k == m and m == o:
                            player = await self.bot.coc.get_player(i)
                            player_name += f'{idx + 1:<3}{j:<5}{l:<4}{p:}/{n:<3}{player.name:<16}\n'
        colour_clan = await clan_embed_colour(clan.level)
        if not player_name:
            e = discord.Embed(description="No one attacked yet", timestamp=datetime.utcnow(), colour=colour_clan)
        else:
            e = discord.Embed(
                description=f"CWL Players Leaderboard\n```#  Stars  % Att.     IGN         \n{player_name}```",
                timestamp=datetime.utcnow(), colour=colour_clan)
        e.set_author(name=f'{clan.name} {clan.tag}', icon_url=clan.badge.url)
        await message.edit(embed=e)

    @cwl.command()
    async def stars(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_group(ctx, clan_tag, position)
            clan, cwl_group = data
            await self.cwl_total_stars(ctx, cwl_group, clan)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    @staticmethod
    async def cwl_clans_ranking(ctx, group):
        if group.state == 'preparation':
            embed = ctx.error_helper.error_embed(description='Clan War League group is currently in Preparation Day!')
            return await ctx.send(embed=embed)

        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        import math
        clan_tags = []
        total_destruction = {}
        clan_stars = {}
        final_data = []
        for clan in group.clans:
            clan_tags.append(clan.tag)
        for clan_tag in clan_tags:
            async for war in group.get_wars_for_clan(clan_tag):
                bonus_stars = 10 if war.status == 'won' else 0
                try:
                    clan_stars[war.clan.tag] += war.clan.stars + bonus_stars
                except KeyError:
                    clan_stars[war.clan.tag] = war.clan.stars + bonus_stars

                total_clan_dest = 3000 if war.team_size == 30 else 1500
                try:
                    total_destruction[war.clan.tag] += math.trunc(total_clan_dest * war.clan.destruction / 100)
                except KeyError:
                    total_destruction[war.clan.tag] = math.trunc(total_clan_dest * war.clan.destruction / 100)
        for tag in clan_tags:
            clan = await ctx.coc.get_clan(tag)
            final_data.append([clan.name, tag, clan_stars.get(tag, 0), total_destruction.get(tag, 0)])
        final_data.sort(key=lambda star: (star[2], star[3]), reverse=True)
        data_to_send = ""
        for index, data in enumerate(final_data):
            data_to_send += f'{index + 1}. {data[2]:<4} {data[3]:<6} {data[1]:<10} {data[0]}\n'
        embed = discord.Embed(title=f'{datetime.now().strftime("%B")} CWL Clan Rankings',
                              description=f"```#  🌟    🔥    Clan Tag   Clan Name\n{data_to_send}```",
                              color=ctx.green, timestamp=datetime.utcnow())
        await message.edit(embed=embed)

    @cwl.command()
    async def ranks(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_group(ctx, clan_tag, position)
            clan, cwl_group = data
            await self.cwl_clans_ranking(ctx, cwl_group)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    async def rosters_helper(self, ctx, war, clan_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        msg = await ctx.send(embed=embed)
        all_tag = []
        for clan in war.league_group.clans:
            all_tag.append(clan.tag)
        clan_th_1 = ""
        clan_th_2 = ""
        clan_th_3 = ""
        clan_th_4 = ""
        clan_th_5 = ""
        clan_th_6 = ""
        clan_th_7 = ""
        clan_th_8 = ""
        e = discord.Embed(title=f'{datetime.now().strftime("%B")} CWL Roster', colour=0x1faaea)
        for x in war.league_group.clans:
            clan_detail_1 = {}
            for a in sorted(x.members, key=lambda p: p.town_hall, reverse=True):
                th = a.town_hall
                if th not in clan_detail_1:
                    clan_detail_1[th] = 0
                clan_detail_1[th] += 1
            if x.tag == all_tag[0]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_1 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_1 += "\n"
                e.add_field(name=f"1. {x.name} - {x.tag}", value=clan_th_1, inline=False)
            elif x.tag == all_tag[1]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_2 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_2 += "\n"
                e.add_field(name=f"2. {x.name} - {x.tag}", value=clan_th_2, inline=False)
            elif x.tag == all_tag[2]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_3 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_3 += "\n"
                e.add_field(name=f"3. {x.name} - {x.tag}", value=clan_th_3, inline=False)
            elif x.tag == all_tag[3]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_4 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_4 += "\n"
                e.add_field(name=f"4. {x.name} - {x.tag}", value=clan_th_4, inline=False)
            elif x.tag == all_tag[4]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_5 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_5 += "\n"
                e.add_field(name=f"5. {x.name} - {x.tag}", value=clan_th_5, inline=False)
            elif x.tag == all_tag[5]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_6 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_6 += "\n"
                e.add_field(name=f"6. {x.name} - {x.tag}", value=clan_th_6, inline=False)
            elif x.tag == all_tag[6]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_7 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_7 += "\n"
                e.add_field(name=f"7. {x.name}", value=clan_th_7, inline=False)
            elif x.tag == all_tag[7]:
                xy = 0
                for i in clan_detail_1:
                    xy += 1
                    a = clan_detail_1[i]
                    emoji = town_hall_emojis[i]
                    clan_th_8 += f"{emoji} `{a}` "
                    if xy == 5:
                        xy = 0
                        clan_th_8 += "\n"
                e.add_field(name=f"8. {x.name} - {x.tag}", value=clan_th_8, inline=False)
        cwl_round_number = await war_rounds(clan_tags, war.opponent.tag)
        e.set_footer(text='Round ' + cwl_round_number, icon_url=self.bot.user.avatar_url)
        await msg.edit(embed=e)

    @cwl.command()
    async def roster(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.rosters_helper(ctx, war, clan_tags)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    async def players_helper(self, ctx, war, clan_tags, war_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        msg = await ctx.send(embed=embed)
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        async for x in self.bot.coc.get_league_wars(war_tags=war_tags, clan_tag=war.clan.tag):
            if len(war.league_group.rounds) == 1:
                if x.opponent.tag == clan_tags[0]:
                    b = await war_players(x.clan, x.opponent, 'Round 1')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=b)
            elif len(war.league_group.rounds) == 2:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_1)
                    await msg.add_reaction("1️⃣")
                    await msg.add_reaction("2️⃣")
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 3:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2 ')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await war_players(x.clan, x.opponent, 'Round 3')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_2)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            if len(war.league_group.rounds) == 4:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await war_players(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await war_players(x.clan, x.opponent, 'Round 4')
                    await asyncio.sleep(1)
                    await msg.edit(embed=clan_round_3)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 5:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await war_players(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await war_players(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await war_players(x.clan, x.opponent, 'Round 5')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_4)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣",
                                                                         "5️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 6:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await war_players(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await war_players(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await war_players(x.clan, x.opponent, 'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    clan_round_6 = await war_players(x.clan, x.opponent, 'Round 6')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_5)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 7:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await war_players(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await war_players(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await war_players(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await war_players(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await war_players(x.clan, x.opponent, 'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    if x.state == "preparation":
                        clan_round_6 = await war_players(x.clan, x.opponent, 'Round 6')
                    elif x.state == "inWar":
                        clan_round_6 = await war_players(x.clan, x.opponent, 'Round 6')
                    else:
                        clan_round_6 = await war_players(x.clan, x.opponent, 'Round 6')
                elif x.opponent.tag == clan_tags[6]:
                    if x.state == "preparation":
                        clan_round_7 = await war_players(x.clan, x.opponent, 'Round 7')
                    elif x.state == "inWar":
                        clan_round_7 = await war_players(x.clan, x.opponent, 'Round 7')
                    else:
                        clan_round_7 = await war_players(x.clan, x.opponent, 'Round 7')
                    await asyncio.sleep(0.5)
                    if war.opponent.tag == clan_tags[6]:
                        await msg.edit(embed=clan_round_7)
                    else:
                        await msg.edit(embed=clan_round_6)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣",
                                                                         "6️⃣", "7️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "7️⃣":
                                await msg.edit(embed=clan_round_7)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break

    @cwl.command()
    async def players(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.players_helper(ctx, war, clan_tags, war_tags)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    async def rounds_helper(self, ctx, war, clan_tags, war_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        msg = await ctx.send(embed=embed)
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        async for x in self.bot.coc.get_league_wars(war_tags=war_tags, clan_tag=war.clan.tag):
            if len(war.league_group.rounds) == 1:
                if x.opponent.tag == clan_tags[0]:
                    b = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time, 'Round 1')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=b)
            elif len(war.league_group.rounds) == 2:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                              'Round 2')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_1)
                    await msg.add_reaction("1️⃣")
                    await msg.add_reaction("2️⃣")
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 3:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time, 'Round 2 ')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                              'Round 3')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_2)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 4:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                              'Round 4')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_3)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 5:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                              'Round 5')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_4)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                     u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣",
                                                                         "5️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 6:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time, 'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    clan_round_6 = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                              'Round 6')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_5)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add",
                                                                     check=lambda r, u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break
            elif len(war.league_group.rounds) == 7:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                           'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    if x.state == "preparation":
                        clan_round_6 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                  x.start_time.time, 'Round 6')
                    elif x.state == "inWar":
                        clan_round_6 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                          'Round 6')
                    else:
                        clan_round_6 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                               'Round 6')
                elif x.opponent.tag == clan_tags[6]:
                    if x.state == "preparation":
                        clan_round_7 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                  x.start_time.time, 'Round 7')
                    elif x.state == "inWar":
                        clan_round_7 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                          'Round 7')
                    else:
                        clan_round_7 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                               'Round 7')
                    await asyncio.sleep(0.5)
                    if war.opponent.tag == clan_tags[6]:
                        await msg.edit(embed=clan_round_7)
                    else:
                        await msg.edit(embed=clan_round_6)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add",
                                                                     check=lambda r, u: r.message.id == msg.id and str(r) in
                                                                     ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"] and u == ctx.author,
                                                                     timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "3️⃣":
                                await msg.edit(embed=clan_round_3)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "4️⃣":
                                await msg.edit(embed=clan_round_4)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "5️⃣":
                                await msg.edit(embed=clan_round_5)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "6️⃣":
                                await msg.edit(embed=clan_round_6)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "7️⃣":
                                await msg.edit(embed=clan_round_7)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            try:
                                await msg.clear_reactions()
                            except:
                                pass
                            finally:
                                break

    @cwl.command()
    async def rounds(self, ctx, clan_tag=None, position=None):
        try:
            data = await self.user_clan_war(ctx, clan_tag, position)
            war, clan_tags, war_tags = data
            await self.rounds_helper(ctx, war, clan_tags, war_tags)
        except TypeError:
            await ctx.send(f"**Correct way to run the command is: {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")

    @cwl.command()
    @commands.cooldown(3, 15, commands.BucketType.user)
    async def export(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = ctx.error_helper.error_embed(description="Run this command with Clan Tag")
            return await ctx.send(embed=embed)
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            raise WrongTagError()
        try:
            group = await self.bot.coc.get_league_group(clan_tag)
            query = """INSERT INTO war_tags (clan_tag, war_tags) VALUES ($1, $2) ON CONFLICT(clan_tag) DO UPDATE SET
                war_tags = excluded.war_tags"""
            await ctx.db.execute(query, clan_tag, [item for elem in group.rounds for item in elem])
        except (coc.NotFound, coc.GatewayError):
            # query = """SELECT war_tags FROM war_tags WHERE clan_tag = $1"""
            # fetch = await ctx.db.fetch(query, clan_tag)
            # if not fetch:
            raise NotInCWLError()
            # war_tags = [n for n in fetch][0]

        if group.state == 'preparation':
            embed = ctx.error_helper.error_embed(
                description="Clan War League Group is currently in Preparation day.")
            return await ctx.send(embed=embed)

        message = await ctx.send(
            embed=discord.Embed(description="Generating Excel Data <a:loading:784651381419409408>"))
        data = {}
        opponent_tags = []
        final_data = []
        stars = {}
        total_destruction = {}
        defense_percentage = {}
        defence_take = {}
        player_attacks = {}
        war_attacks_one, war_attacks_two, war_attacks_three, war_attacks_four, war_attacks_five, war_attacks_six, \
            war_attacks_seven = {}, {}, {}, {}, {}, {}, {}
        helper = {1: war_attacks_one, 2: war_attacks_two, 3: war_attacks_three, 4: war_attacks_four,
                  5: war_attacks_five, 6: war_attacks_six, 7: war_attacks_seven}

        for clan in group.clans:
            if clan.tag == clan_tag:
                for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                    data[x.tag] = {'name': x.name, 'town_hall': x.town_hall}

        async for war in group.get_wars_for_clan(clan_tag):
            opponent_tags.append(war.opponent.tag)

        async for war in group.get_wars_for_clan(clan_tag):
            for i in range(0, len(group.rounds)):
                for member in war.clan.members:
                    if war.opponent.tag == opponent_tags[i]:
                        war_attacks = helper[i + 1]
                        war_attacks[member.tag] = war_attacks.get(member.tag, 0) + member.star_count

        async for war in group.get_wars_for_clan(clan_tag):
            for member in war.clan.members:
                try:
                    stars[member.tag] += member.star_count
                except KeyError:
                    stars[member.tag] = member.star_count

            for member in war.clan.members:
                for x in member.attacks:
                    try:
                        total_destruction[member.tag] += x.destruction
                    except KeyError:
                        total_destruction[member.tag] = x.destruction

            for member in war.clan.members:
                count = 0
                try:
                    player_attacks[member.tag] += count + 1
                except KeyError:
                    player_attacks[member.tag] = count + 1

            for member in war.clan.members:
                try:
                    if member.best_opponent_attack.stars == 3:
                        try:
                            defence_take[member.tag] += 1
                        except KeyError:
                            defence_take[member.tag] = 1
                except AttributeError:
                    pass

                for defense in member.defenses:
                    try:
                        defense_percentage[member.tag] += defense.destruction
                    except KeyError:
                        defense_percentage[member.tag] = defense.destruction

        for x, y in data.items():
            final_data.append([y['name'], x, y['town_hall'], *[helper[i].get(x, "x") for i in helper], stars.get(x, 0),
                               total_destruction.get(x, 0), player_attacks.get(x, 'x'), defence_take.get(x, 'x'),
                               defense_percentage.get(x, 'x')])

        final_data.sort(key=lambda star: (star[10], star[11]), reverse=True)

        final_data.insert(0, ['Player Name', 'Player Tag', 'Town Hall', 'War 1 Star(s)', 'War 2 Star(s)',
                              'War 3 Star(s)', 'War 4 Star(s)', 'War 5 Star(s)', 'War 6 Star(s)', 'War 7 Star(s)',
                              'Total Stars', 'Total Destruction', 'Rounds Played', 'Defence Take', 'Total Defence'])
        wb = Workbook()
        ws = wb.active

        for row_data in final_data:
            ws.append(row_data)

        cells = ['A1', 'B1', 'C1', 'D1', 'E1', 'F1', 'G1', 'H1', 'I1', 'J1', 'K1', 'L1', 'M1', 'N1', 'O1']
        for cell in cells:
            ws[cell].font = Font(bold=True)

        columns = [('A', 19), ('B', 17), ('C', 10), ('D', 13), ('E', 13), ('F', 13), ('G', 13), ('H', 13), ('I', 13),
                   ('J', 13), ('K', 11), ('L', 17), ('M', 15), ('N', 14), ('O', 14)]
        for column_name, column_width in columns:
            ws.column_dimensions[column_name].width = column_width

        for row in ws[1:ws.max_row]:
            for cell_number in range(15):
                cell = row[cell_number]
                cell.alignment = Alignment(horizontal='center')

        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'),
                             bottom=Side(style='thin'))

        row_count = 0
        colours = random.choice(['CD6155', 'EC7063', 'AF7AC5', '5DADE2', '48C9B0', 'EB984E'])
        for rows in ws.iter_rows(min_row=1, max_row=len(data) + 1, min_col=1, max_col=15):
            row_count += 1
            if row_count % 2 != 0:
                for cell in rows:
                    cell.fill = PatternFill(start_color=colours, end_color=colours, fill_type="lightDown")
                    cell.border = thin_border
            else:
                for cell in rows:
                    cell.fill = PatternFill(start_color='ffffff', end_color='ffffff', fill_type="solid")
                    cell.border = thin_border

        clan = await ctx.coc.get_clan(clan_tag)
        wb.save(f"{clan.name}.xlsx")
        await ctx.send(file=discord.File(f"{clan.name}.xlsx"))
        embed = discord.Embed()
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"{emojis.cwl_badge[clan.war_league.name]} {clan.war_league.name}"
        embed.set_thumbnail(url=clan.badge.url)
        await message.edit(embed=embed)


def setup(bot):
    bot.add_cog(ClanWarLeague(bot))
