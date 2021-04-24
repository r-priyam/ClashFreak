import coc
import discord
import asyncio
from coc import utils
from datetime import datetime
from discord.ext import commands
from cogs.utils.emojis import town_hall_emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import town_hall_emojis, blue_numbers, red_numbers
from cogs.utils.time_danny import human_timedelta
from cogs.utils.clan_war_league import cwl_player, cwl_attacks, CWL_test, \
    war_rounds, cwl_war_test, cwl_preparation_test, cwl_war_last_test
from cogs.utils.custom_error import DatabaseError, WrongPosition, WrongTag, ZeroPosition, Negative, NotFound, NotInCWLError, PrivateWarLog

error_colour = 0xff3333
fetch_data = 0x33ccff


async def h_clan(war):
    player_clan = ""
    players = await war.get_detailed_members().flatten()
    for idx, player in enumerate(players):
        player_clan += f'{idx + 1:<3}{player.town_hall:<3}{player.name}\n'
    return player_clan


async def opponent(war):
    opponent_clan = ""
    players = await war.get_detailed_members().flatten()
    for idx, player in enumerate(players):
        opponent_clan += f'{idx + 1:<3}{player.town_hall:<3}{player.name}\n'
    return opponent_clan


async def test_war(home_clan, oppo_clan, round):
    colour = await clan_embed_colour(home_clan.level)
    e = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    test_clan = await h_clan(home_clan)
    e.add_field(name=f'{home_clan} members', value=f'```#  TH In Game Name\n{test_clan}```', inline=False)
    opponent_clan = await h_clan(oppo_clan)
    e.add_field(name=f'{oppo_clan} members', value=f'```#  TH In Game Name\n{opponent_clan}```', inline=False)
    e.set_author(name=home_clan, icon_url=home_clan.badge.url)
    e.set_footer(text=round)
    return e


async def round_check(clan_tags, opponent_tag):
    return clan_tags.index(opponent_tag) + 1


class CWL(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
            return False
        return True

    @commands.group(name="cwl")
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def cwl(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands available for cwl\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}cwl war ClanTag     `\n"
                                          f"• `{ctx.prefix}cwl squad ClanTag   `\n"
                                          f"• `{ctx.prefix}cwl stars ClanTag   `\n"
                                          f"• `{ctx.prefix}cwl roster ClanTag  `\n"
                                          f"• `{ctx.prefix}cwl rounds ClanTag  `\n"
                                          f"• `{ctx.prefix}cwl players ClanTag `\n"
                                          f"• `{ctx.prefix}cwl attacks ClanTag `\n\n"
                                          f"Please run **{ctx.prefix}help cwl** for more help.\n"
                                          f"**If you have linked any account to __Bot__ then you can \nalso do `{ctx.prefix}player command 1 or 2`**\n"
                                          f"Please run **{ctx.prefix}help db** for further help.",
                              color=0x1faaea)
            e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
            await ctx.send(embed=e)

    @cwl.before_invoke
    async def before_activity(self, ctx):
        await ctx.trigger_typing()

    async def say_squad(self, ctx, clan_tag, msg):
        try:
            test = await self.bot.coc.get_current_war(clan_tag)
        except coc.PrivateWarLog:
            embed = discord.Embed(title="Error",
                                  description="Clan is not in CWL. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        if test is None:
            a = coc.WarRound.current_preparation
        else:
            a = coc.WarRound.current_war
        war = await self.bot.coc.get_current_war(clan_tag, cwl_round=a)
        if not war.is_cwl:
            e = discord.Embed(
                title="Error",
                description="Clan is currently not in cwl",
                colour=error_colour
            )
            await msg.edit(embed=e)
        else:
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            r_check = await round_check(clan_tags, war.opponent.tag)
            if r_check == 6 and war.state == 'warEnded':
                war = await self.bot.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        players = await cwl_player(war, clan_tag)
        try:
            await asyncio.sleep(0.5)
            await msg.edit(embed=players[0])
            await ctx.send(embed=players[1])
        except IndexError:
            await asyncio.sleep(0.5)
            await msg.edit(embed=players[0])

    @cwl.command()
    async def squad(self, ctx, clan_tag=None, pos=None):
        query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
        if clan_tag is pos is None:
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}link c #clantag`. To look for an individual clan please run "
                                                  f"`{ctx.prefix}cwl squad #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            await self.say_squad(ctx, clan_tag, msg)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans."
                                    f" To link a new clan use `{ctx.prefix}add clan/c #clantag`",
                        color=error_colour)
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                await self.say_squad(ctx, clan_tag, msg)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.",
                    color=error_colour)
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                if not utils.is_valid_tag(clan_tag):
                    e = discord.Embed(
                        title="Error",
                        description="Please provide the valid clan tag!",
                        colour=error_colour
                    )
                    await msg.edit(embed=e)
                    return
                await self.say_squad(ctx, clan_tag, msg)

    @staticmethod
    async def user_clan_war(ctx, clan_tag=None, position=None):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if clan_tag is position is None:
            if not fetch:
                raise DatabaseError()
            try:
                war = await ctx.coc.get_current_war([n[0] for n in fetch][0])
            except coc.NotFound:
                raise NotFound()
            except coc.PrivateWarLog:
                raise PrivateWarLog()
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
            return war, clan_tags
        elif clan_tag is not position is None:
            if clan_tag.isdigit():
                if int(clan_tag) == 0:
                    raise ZeroPosition()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][position - 1]
                except IndexError:
                    raise WrongPosition()
                try:
                    war = await ctx.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    raise NotFound()
                except coc.PrivateWarLog:
                    raise PrivateWarLog()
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
                return war, clan_tags
            elif clan_tag[0] == '-':
                raise Negative()
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    raise WrongTag()
                try:
                    war = await ctx.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    raise NotFound()
                except coc.PrivateWarLog:
                    raise PrivateWarLog()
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
                return war, clan_tags

    async def cwl_war(self, ctx, war, clan_tags):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        clan_composition = {}
        players = await war.clan.members.flatten()
        for member in sorted(players, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in clan_composition:
                clan_composition[member.town_hall] = 0
            clan_composition[member.town_hall] += 1

        opponent_composition = {}
        players = await war.opponent.members.flatten()
        for member in sorted(players, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in opponent_composition:
                opponent_composition[member.town_hall] = 0
            opponent_composition[member.town_hall] += 1

        clan_compo = ""
        for town_hall, count in clan_composition.items():
            town_hall_emoji = town_hall_emojis[town_hall]
            numbers_emoji = blue_numbers[count]
            clan_compo += f"{town_hall_emoji} {numbers_emoji} "

        opponent_compo = ""
        for town_hall, count in clan_composition.items():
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
            e.add_field(name="Clans Roaster",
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
            e.add_field(name="Clans Roaster",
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
            e.add_field(name="Roaster",
                        value=f"**{war.clan.name}**\n{clan_compo}\n\n**{war.opponent.name}**\n{opponent_compo}",
                        inline=False)

            if war.status == 'lost':
                e.set_footer(text=f"War Lost {round}", icon_url=self.bot.user.avatar_url)
                e.colour = ctx.red
            elif war.status == 'tie':
                e.set_footer(text=f"War Tied {round}", icon_url=self.bot.user.avatar_url)
                e.colour = 0xFF6600
            elif war.status == 'won':
                e.set_footer(text=f"War Won {round}", icon_url=self.bot.user.avatar_url)
                e.colour = ctx.green
            await message.edit(embed=e)

    @cwl.command()
    async def war(self, ctx, clan_tag=None, position=None):
        data = await self.user_clan_war(ctx, clan_tag, position)
        war, clan_tags = data
        await self.cwl_war(ctx, war, clan_tags)

    async def cwl_attacks_helper(self, ctx, msg, clan_tag):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        try:
            test = await self.bot.coc.get_current_war(clan_tag)
        except coc.PrivateWarLog:
            embed = discord.Embed(title="Error",
                                  description="Clan is not in CWL. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        if test is None:
            a = coc.WarRound.current_preparation
        else:
            a = coc.WarRound.current_war
        war = await self.bot.coc.get_current_war(clan_tag, cwl_round=a)
        if not war.is_cwl:
            e = discord.Embed(
                title="Error",
                description="Clan is currently not in cwl",
                colour=error_colour
            )
            await msg.edit(embed=e)
            return
        else:
            tags_list = [item for elem in war.league_group.rounds for item in elem]
        clan_tags = []
        async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
            clan_tags.append(x.opponent.tag)
        r_check = await round_check(clan_tags, war.opponent.tag)
        if r_check == 6 and war.state == 'warEnded':
            war = await self.bot.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        war_rounds_cwl = await self.bot.coc.get_league_group(clan_tag)
        flat_list = [item for elem in war_rounds_cwl.rounds for item in elem]
        clan_tags = []
        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
            clan_tags.append(x.opponent.tag)

        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"] and u == ctx.author,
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"] and u == ctx.author,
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
                            return await msg.clear_reactions()

    @cwl.command()
    async def attacks(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}link c #clantag`. To look for an individual clan please run "
                                                  f"`{ctx.prefix}cwl attacks #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            await self.cwl_attacks_helper(ctx, msg, clan_tag)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{ctx.prefix}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                await self.cwl_attacks_helper(ctx, msg, clan_tag)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    e = discord.Embed(
                        title="Error",
                        description="Please provide the valid clan tag!",
                        colour=error_colour
                    )
                    await msg.edit(embed=e)
                    return
                await self.cwl_attacks_helper(ctx, msg, clan_tag)

    @cwl.command()
    async def stars(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{ctx.prefix}cwl stars #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            try:
                clan = await self.bot.coc.get_clan(clan_tag)
                group = await self.bot.coc.get_league_group(clan_tag)
                a = await CWL_test.cwl_total_stars(self, group, clan, clan_tag)
                await asyncio.sleep(0.3)
                await msg.edit(embed=a)
            except coc.NotFound:
                await asyncio.sleep(0.3)
                await msg.edit(embed=discord.Embed(title="Error",
                                                   description="Clan for the provided tag doesn't exist or clan is not in CWL",
                                                   colour=error_colour))
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",

                                          description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{ctx.prefix}cwl stars #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    db_clan = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans"
                                    f"To link a new clan use `{ctx.prefix}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                try:
                    clan = await self.bot.coc.get_clan(db_clan)
                    group = await self.bot.coc.get_league_group(db_clan)
                    a = await CWL_test.cwl_total_stars(self, group, clan, clan)
                    await asyncio.sleep(0.3)
                    await msg.edit(embed=a)
                except coc.NotFound:
                    await asyncio.sleep(0.3)
                    await msg.edit(embed=discord.Embed(title="Error",
                                                       description="Clan for the provided tag doesn't exist or clan is not in CWL",
                                                       colour=error_colour))
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await msg.edit(embed=embed)
                    return
                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                    group = await self.bot.coc.get_league_group(clan_tag)
                    a = await CWL_test.cwl_total_stars(self, group, clan, clan_tag)
                    await asyncio.sleep(0.3)
                    await msg.edit(embed=a)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist or clan is not in CWL.",
                                          colour=error_colour)
                    await msg.edit(embed=embed)

    async def roaster_helper(self, msg, clan_tag):
        try:
            test = await self.bot.coc.get_current_war(clan_tag)
        except coc.PrivateWarLog:
            embed = discord.Embed(title="Error",
                                  description="Clan is not in CWL. Please check your tag!")
            await msg.edit(embed=embed)
            return
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!")
            await msg.edit(embed=embed)
            return
        if test is None:
            a = coc.WarRound.current_preparation
        else:
            a = coc.WarRound.current_war
        war = await self.bot.coc.get_current_war(clan_tag, cwl_round=a)
        if not war.is_cwl:
            e = discord.Embed(
                title="Error",
                description="Clan is currently not in cwl",
                colour=error_colour
            )
            await msg.edit(embed=e)
            return
        else:
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            r_check = await round_check(clan_tags, war.opponent.tag)
            if r_check == 6 and war.state == 'warEnded':
                war = await self.bot.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        tags_list = [item for elem in war.league_group.rounds for item in elem]
        clan_tags = []
        async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
            clan_tags.append(x.opponent.tag)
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
        round = await war_rounds(clan_tags, war.opponent.tag)
        e.set_footer(text=round, icon_url=url)
        await msg.edit(embed=e)

    @cwl.command()
    async def roster(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}link c #clantag`. To look for an individual clan please run "
                                                  f"`{ctx.prefix}roster #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            clan_tag = coc.utils.correct_tag(clan_tag)
            await self.roaster_helper(msg, clan_tag)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans"
                                    f"To link a new clan use `{ctx.prefix}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                await self.roaster_helper(msg, clan_tag)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await msg.edit(embed=embed)
                    return
                await self.roaster_helper(msg, clan_tag)

    async def players_helper(self, ctx, msg, clan_tag):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        try:
            test = await self.bot.coc.get_current_war(clan_tag)
        except coc.PrivateWarLog:
            embed = discord.Embed(title="Error",
                                  description="Clan is not in CWL. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        if test is None:
            a = coc.WarRound.current_preparation
        else:
            a = coc.WarRound.current_war
        war = await self.bot.coc.get_current_war(clan_tag, cwl_round=a)
        if not war.is_cwl:
            e = discord.Embed(
                title="Error",
                description="Clan is currently not in cwl",
                colour=error_colour
            )
            await msg.edit(embed=e)
            return
        else:
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            r_check = await round_check(clan_tags, war.opponent.tag)
            if r_check == 6 and war.state == 'warEnded':
                war = await self.bot.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        war_rounds_cwl = await self.bot.coc.get_league_group(clan_tag)
        flat_list = [item for elem in war_rounds_cwl.rounds for item in elem]
        clan_tags = []
        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
            clan_tags.append(x.opponent.tag)
        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
            if len(war.league_group.rounds) == 1:
                if x.opponent.tag == clan_tags[0]:
                    b = await test_war(x.clan, x.opponent, 'Round 1')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=b)
            elif len(war.league_group.rounds) == 2:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_1)
                    await msg.add_reaction("1️⃣")
                    await msg.add_reaction("2️⃣")
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            return await msg.clear_reactions()
            elif len(war.league_group.rounds) == 3:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2 ')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await test_war(x.clan, x.opponent, 'Round 3')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_2)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
            if len(war.league_group.rounds) == 4:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await test_war(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await test_war(x.clan, x.opponent, 'Round 4')
                    await asyncio.sleep(1)
                    await msg.edit(embed=clan_round_3)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
            elif len(war.league_group.rounds) == 5:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await test_war(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await test_war(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await test_war(x.clan, x.opponent, 'Round 5')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_4)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
            elif len(war.league_group.rounds) == 6:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await test_war(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await test_war(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await test_war(x.clan, x.opponent, 'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    clan_round_6 = await test_war(x.clan, x.opponent, 'Round 6')
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=clan_round_5)
                    for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"):
                        await asyncio.sleep(0.3)
                        await msg.add_reaction(emoji)
                    while True:
                        try:
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
            elif len(war.league_group.rounds) == 7:
                if x.opponent.tag == clan_tags[0]:
                    clan_round_1 = await test_war(x.clan, x.opponent, 'Round 1')
                elif x.opponent.tag == clan_tags[1]:
                    clan_round_2 = await test_war(x.clan, x.opponent, 'Round 2')
                elif x.opponent.tag == clan_tags[2]:
                    clan_round_3 = await test_war(x.clan, x.opponent, 'Round 3')
                elif x.opponent.tag == clan_tags[3]:
                    clan_round_4 = await test_war(x.clan, x.opponent, 'Round 4')
                elif x.opponent.tag == clan_tags[4]:
                    clan_round_5 = await test_war(x.clan, x.opponent, 'Round 5')
                elif x.opponent.tag == clan_tags[5]:
                    if x.state == "preparation":
                        clan_round_6 = await test_war(x.clan, x.opponent, 'Round 6')
                    elif x.state == "inWar":
                        clan_round_6 = await test_war(x.clan, x.opponent, 'Round 6')
                    else:
                        clan_round_6 = await test_war(x.clan, x.opponent, 'Round 6')
                elif x.opponent.tag == clan_tags[6]:
                    if x.state == "preparation":
                        clan_round_7 = await test_war(x.clan, x.opponent, 'Round 7')
                    elif x.state == "inWar":
                        clan_round_7 = await test_war(x.clan, x.opponent, 'Round 7')
                    else:
                        clan_round_7 = await test_war(x.clan, x.opponent, 'Round 7')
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"] and u == ctx.author,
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
                            return await msg.clear_reactions()

    @cwl.command()
    async def players(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}link c #clantag`. "
                                                  f"To look for an individual clan please run `{ctx.prefix}cwl players #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            await self.players_helper(ctx, msg, clan_tag)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{ctx.prefix}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                await self.players_helper(ctx, msg, clan_tag)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    e = discord.Embed(
                        title="Error",
                        description="Please provide the valid clan tag!",
                        colour=error_colour
                    )
                    await msg.edit(embed=e)
                    return
                await self.players_helper(ctx, msg, clan_tag)

    async def rounds_helper(self, ctx, msg, clan_tag):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        try:
            test = await self.bot.coc.get_current_war(clan_tag)
        except coc.PrivateWarLog:
            embed = discord.Embed(title="Error",
                                  description="Clan is not in CWL. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                  colour=error_colour)
            await msg.edit(embed=embed)
            return
        if test is None:
            a = coc.WarRound.current_preparation
        else:
            a = coc.WarRound.current_war
        war = await self.bot.coc.get_current_war(clan_tag, cwl_round=a)
        if not war.is_cwl:
            e = discord.Embed(
                title="Error",
                description="Clan is currently not in cwl",
                colour=error_colour
            )
            await msg.edit(embed=e)
        else:
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            r_check = await round_check(clan_tags, war.opponent.tag)
            if r_check == 6 and war.state == 'warEnded':
                war = await self.bot.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        war_rounds_cwl = await self.bot.coc.get_league_group(clan_tag)
        flat_list = [item for elem in war_rounds_cwl.rounds for item in elem]
        clan_tags = []
        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
            clan_tags.append(x.opponent.tag)

        async for x in self.bot.coc.get_league_wars(war_tags=flat_list, clan_tag=clan_tag):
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣"] and u == ctx.author, timeout=60.0)
                            if str(reaction) == "1️⃣":
                                await msg.edit(embed=clan_round_1)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "2️⃣":
                                await msg.edit(embed=clan_round_2)
                                await msg.remove_reaction(reaction, user)
                            elif str(reaction) == "<:10:768856818361171968>":
                                break
                        except asyncio.TimeoutError:
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"] and u == ctx.author, timeout=60.0)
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
                            return await msg.clear_reactions()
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
                            reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                r) in ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣"] and u == ctx.author,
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
                            return await msg.clear_reactions()

    @cwl.command()
    async def rounds(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}link c #clantag`. "
                                                  f"To look for an individual clan please run `{ctx.prefix}cwl rounds #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            await self.rounds_helper(ctx, msg, clan_tag)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{ctx.prefix}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                await self.rounds_helper(ctx, msg, clan_tag)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                if not utils.is_valid_tag(clan_tag):
                    e = discord.Embed(
                        title="Error",
                        description="Please provide the valid clan tag!",
                        colour=error_colour
                    )
                    await msg.edit(embed=e)
                    return
                await self.rounds_helper(ctx, msg, clan_tag)


def setup(bot):
    bot.add_cog(CWL(bot))
