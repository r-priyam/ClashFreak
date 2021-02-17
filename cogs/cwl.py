import coc
import discord
import asyncio
from coc import utils
from datetime import datetime
from discord.ext import commands
from cogs.utils.emojis import townhall_emoji
from cogs.utils.colours import clan_embed_colour
from cogs.utils.clan_war_league import cwl_preparation, cwl_war, cwl_player, cwl_attacks, CWL_test, cwl_war_last, \
    war_rounds, cwl_war_test, cwl_preparation_test, cwl_war_last_test

error_colour = 0xff3333
fetch_data = 0x33ccff
url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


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


async def cwl_players_clan(war):
    colour = await clan_embed_colour(war.clan.level)
    embeds = []
    max_embed = 36
    e = discord.Embed(title="",
                      description=f"**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**\n\n**War Against - {war.opponent.name}**\n\n"
                                  f"<:join:787300698030342185>`BK AQ GW RC       Name        `\n")
    embeds.append(e)
    async for player in war.clan.get_detailed_members():
        bk = player.get_hero("Barbarian King")
        if bk is None:
            bkl = "-"
        else:
            bkl = bk.level
        aq = player.get_hero("Archer Queen")
        if aq is None:
            aql = "-"
        else:
            aql = aq.level
        gw = player.get_hero("Grand Warden")
        if gw is None:
            gwl = "-"
        else:
            gwl = gw.level
        rc = player.get_hero("Royal Champion")
        if rc is None:
            rcl = "-"
        else:
            rcl = rc.level
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**\n\n**War Against - {war.opponent.name}**\n\n"
                                          f"<:join:787300698030342185>`BK AQ GW RC       Name        `\n")
            embeds.append(e)
        e.description += f'{townhall_emoji[player.town_hall]}`{bkl:<3}{aql:<3}{gwl:<3}{rcl:<4}{player.name:<17}`\n'
        e.colour = colour
        e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def cwl_players_clan_opponent(war):
    colour = await clan_embed_colour(war.clan.level)
    embeds = []
    max_embed = 36
    e = discord.Embed(title="",
                      description=f"**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**\n\n**War Against - {war.opponent.name}**\n\n"
                                  f"<:join:787300698030342185>`BK AQ GW RC       Name        `\n")
    embeds.append(e)
    async for player in war.clan.get_detailed_members():
        bk = player.get_hero("Barbarian King")
        if bk is None:
            bkl = "-"
        else:
            bkl = bk.level
        aq = player.get_hero("Archer Queen")
        if aq is None:
            aql = "-"
        else:
            aql = aq.level
        gw = player.get_hero("Grand Warden")
        if gw is None:
            gwl = "-"
        else:
            gwl = gw.level
        rc = player.get_hero("Royal Champion")
        if rc is None:
            rcl = "-"
        else:
            rcl = rc.level
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**\n\n**War Against - {war.opponent.name}**\n\n"
                                          f"<:join:787300698030342185>`BK AQ GW RC       Name        `\n")
            embeds.append(e)
        e.description += f'{townhall_emoji[player.town_hall]}`{bkl:<3}{aql:<3}{gwl:<3}{rcl:<4}{player.name:<17}`\n'
        e.colour = colour
        e.set_footer(text=f'Page - 2/2', icon_url=url)
    return embeds


async def round_check(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class CWL(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="cwl")
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def cwl(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands available for cwl\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl war [ClanTag]     `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl squad [ClanTag]   `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl stars [ClanTag]   `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl roster [ClanTag]  `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl rounds [ClanTag]  `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl players [ClanTag] `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl attacks [ClanTag] `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl war #ABC          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl squad #ABC        `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl stars #ABC        `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl roster #ABC       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl rounds #ABC       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl players #ABC      `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl attacks #ABC      `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help cwl** for more help.\n"
                                          f"**If you have linked any account to __Bot__ then you can \nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}player command 1 or 2`**\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help db** for further help.",
                              color=0x1faaea)
            e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
            await ctx.send(embed=e)

    @cwl.command()
    async def squad(self, ctx, clan_tag=None, pos=None):
        query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
        if clan_tag is pos is None:
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. To look for an individual clan please run "
                                                  f"`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl squad #clantag`",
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
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans."
                                    f" To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`",
                        color=error_colour)
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                players = await cwl_player(war, clan_tag)
                try:
                    await msg.edit(embed=players[0])
                    await ctx.send(embed=players[1])
                except IndexError:
                    await msg.edit(embed=players[0])
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.",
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
                players = await cwl_player(war, clan_tag)
                try:
                    await msg.edit(embed=players[0])
                    await ctx.send(embed=players[1])
                except IndexError:
                    await msg.edit(embed=players[0])
                    return

    @cwl.command()
    async def war(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. To look for an individual clan please run "
                                                  f"`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl war #clantag`",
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
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)
            if war.state == "preparation":
                abc = await cwl_preparation(war, clan_tags)
                await msg.edit(embed=abc)
                return
            elif war.state == "inWar":
                abc = await cwl_war(war, clan_tags)
                await msg.edit(embed=abc)
                return
            elif war.state == "warEnded":
                abc = await cwl_war_last(war, clan_tags)
                await msg.edit(embed=abc)
                return
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                    clan_tags.append(x.opponent.tag)
                if war.state == "preparation":
                    abc = await cwl_preparation(war, clan_tags)
                    await msg.edit(embed=abc)
                    return
                elif war.state == "inWar":
                    abc = await cwl_war(war, clan_tags)
                    await msg.edit(embed=abc)
                    return
                elif war.state == "warEnded":
                    abc = await cwl_war_last(war, clan_tags)
                    await msg.edit(embed=abc)
                    return
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                    clan_tags.append(x.opponent.tag)
                if war.state == "preparation":
                    abc = await cwl_preparation(war, clan_tags)
                    await msg.edit(embed=abc)
                    return
                elif war.state == "inWar":
                    abc = await cwl_war(war, clan_tags)
                    await msg.edit(embed=abc)
                    return
                elif war.state == "warEnded":
                    abc = await cwl_war_last(war, clan_tags)
                    await msg.edit(embed=abc)
                    return

    @cwl.command()
    async def attacks(self, ctx, clan_tag=None, pos=None):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. To look for an individual clan please run "
                                                  f"`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl attacks #clantag`",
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
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                clan_tags.append(x.opponent.tag)

            async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=clan_tag):
                if len(war.league_group.rounds) == 1:
                    if x.opponent.tag == clan_tags[0]:
                        b = await test_war(x.clan, x.opponent, 'Round 1')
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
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
                            clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
                        elif x.state == "inWar":
                            clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
                        else:
                            clan_round_6 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
                    elif x.opponent.tag == clan_tags[6]:
                        if x.state == "preparation":
                            clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
                        elif x.state == "inWar":
                            clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
                        else:
                            clan_round_7 = await cwl_attacks(x.clan, clan_tags, x.state, x.opponent, x.start_time.time,
                                                             x.end_time.time)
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
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                await msg.clear_reactions()
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()

    @cwl.command()
    async def stars(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl stars #clantag`",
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
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",

                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl stars #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    db_clan = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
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
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                    return

    @cwl.command()
    async def roster(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. To look for an individual clan please run "
                                                  f"`{self.bot.prefixes.get(ctx.guild.id, '+')}roster #clantag`",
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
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
                        emoji = townhall_emoji[i]
                        clan_th_8 += f"{emoji} `{a}` "
                        if xy == 5:
                            xy = 0
                            clan_th_8 += "\n"
                    e.add_field(name=f"8. {x.name} - {x.tag}", value=clan_th_8, inline=False)
            round = await war_rounds(clan_tags, war.opponent.tag)
            e.set_footer(text=round, icon_url=url)
            await msg.edit(embed=e)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
                            clan_th_8 += f"{emoji} `{a}` "
                            if xy == 5:
                                xy = 0
                                clan_th_8 += "\n"
                        e.add_field(name=f"8. {x.name} - {x.tag}", value=clan_th_8, inline=False)
                round = await war_rounds(clan_tags, war.opponent.tag)
                e.set_footer(text=round, icon_url=url)
                await msg.edit(embed=e)
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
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
                            emoji = townhall_emoji[i]
                            clan_th_8 += f"{emoji} `{a}` "
                            if xy == 5:
                                xy = 0
                                clan_th_8 += "\n"
                        e.add_field(name=f"8. {x.name} - {x.tag}", value=clan_th_8, inline=False)
                round = await war_rounds(clan_tags, war.opponent.tag)
                e.set_footer(text=round, icon_url=url)
                await msg.edit(embed=e)

    @cwl.command()
    async def players(self, ctx, clan_tag=None, pos=None):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl players #clantag`",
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()

    @cwl.command()
    async def rounds(self, ctx, clan_tag=None, pos=None):
        clan_round_1 = ""
        clan_round_2 = ""
        clan_round_3 = ""
        clan_round_4 = ""
        clan_round_5 = ""
        clan_round_6 = ""
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}link c #clantag`. "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}cwl rounds #clantag`",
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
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
                                await msg.clear_reactions()
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                try:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans. "
                                    f"To link a new clan use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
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
                            b = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                           'Round 1')
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=b)
                    elif len(war.league_group.rounds) == 2:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 2')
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
                                    await msg.clear_reactions()
                    elif len(war.league_group.rounds) == 3:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 2 ')
                        elif x.opponent.tag == clan_tags[2]:
                            clan_round_3 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 3')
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
                                    await msg.clear_reactions()
                    elif len(war.league_group.rounds) == 4:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 2')
                        elif x.opponent.tag == clan_tags[2]:
                            clan_round_3 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 3')
                        elif x.opponent.tag == clan_tags[3]:
                            clan_round_4 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 4')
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
                                    await msg.clear_reactions()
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
                            clan_round_4 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 4')
                        elif x.opponent.tag == clan_tags[4]:
                            clan_round_5 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 5')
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
                                    await msg.clear_reactions()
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
                            clan_round_5 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 5')
                        elif x.opponent.tag == clan_tags[5]:
                            clan_round_6 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 6')
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=clan_round_5)
                            for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"):
                                await asyncio.sleep(0.3)
                                await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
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
                            b = await cwl_preparation_test(x.clan, x.opponent, x.team_size, x.start_time.time,
                                                           'Round 1')
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=b)
                    elif len(war.league_group.rounds) == 2:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 2')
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
                                    await msg.clear_reactions()
                    elif len(war.league_group.rounds) == 3:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 2 ')
                        elif x.opponent.tag == clan_tags[2]:
                            clan_round_3 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 3')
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
                                    await msg.clear_reactions()
                    elif len(war.league_group.rounds) == 4:
                        if x.opponent.tag == clan_tags[0]:
                            clan_round_1 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 1')
                        elif x.opponent.tag == clan_tags[1]:
                            clan_round_2 = await cwl_war_last_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                                   'Round 2')
                        elif x.opponent.tag == clan_tags[2]:
                            clan_round_3 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 3')
                        elif x.opponent.tag == clan_tags[3]:
                            clan_round_4 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 4')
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
                                    await msg.clear_reactions()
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
                            clan_round_4 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 4')
                        elif x.opponent.tag == clan_tags[4]:
                            clan_round_5 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 5')
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=clan_round_4)
                            for emoji in ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"):
                                await asyncio.sleep(0.3)
                                await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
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
                                    await msg.clear_reactions()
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
                            clan_round_5 = await cwl_war_test(x.clan, x.opponent, x.team_size, x.end_time.time,
                                                              'Round 5')
                        elif x.opponent.tag == clan_tags[5]:
                            clan_round_6 = await cwl_preparation_test(x.clan, x.opponent, x.team_size,
                                                                      x.start_time.time, 'Round 6')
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
                                    await msg.clear_reactions()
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
                                    await msg.clear_reactions()


def setup(bot):
    bot.add_cog(CWL(bot))
