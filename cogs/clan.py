import asyncio
from datetime import datetime
from time import time

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.colours import clan_embed_colour
from cogs.utils.custom_error import DatabaseError, WrongPositionError, WrongTagError, ZeroPositionError, NegativeError, \
    NotFoundError, DetailsNotFoundError, InvalidArgumentError
from cogs.utils.emojis import town_hall_emojis, blue_numbers, labels, cwl_badge, peach_numbers, black_numbers, \
    sky_blue_numbers, yellow_numbers, red_numbers, light_green_emojis, league
from cogs.utils.error_handler import custom_error_handler

clan_type_emojis = {"open": "<:open:787927605109325824>",
                    "inviteOnly": "<:inviteonly:787927653944524822>",
                    "closed": "<:close:787927741558816798>"
                    }


# noinspection SpellCheckingInspection
class Clan(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.reactions = ["<:backward:830474679411933216>", "<:forward:830474647463002162>"]

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
            return False
        return True

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, DatabaseError):
            embed = ctx.error_helper.error_embed(
                description=f"No Clan is Linked to your profile or to this channel. To link one please do "
                            f"`{ctx.prefix}add clan #ClanTag` for Profile and `{ctx.prefix}link #ClanTag` "
                            f"for channel.\nTo look for an individual clan run "
                            f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, ZeroPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No clan is linked at the position you have provided to your profile. Run `{ctx.prefix}userinfo` to check the "
                            f"position of linked clans. To link a new clan use `{ctx.prefix}add clan #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, NegativeError):
            embed = ctx.error_helper.error_embed(
                description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongTagError):
            embed = ctx.error_helper.error_embed(
                                  description="You didn't give me a proper tag, Please check your tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, NotFoundError):
            embed = ctx.error_helper.error_embed(
                                  description="Clan for the provided tag doesn't exist. Please check your tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, DetailsNotFoundError):
            embed = ctx.error_helper.error_embed(description="Can't find any Clan linked for the user in my database..")
            await ctx.send(embed=embed)
        elif isinstance(error, InvalidArgumentError):
            embed = ctx.error_helper.error_embed(description="Looks like an invalid argument!")
            await ctx.send(embed=embed)
        elif isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        elif isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(f"**{str(error)}**")
        elif isinstance(error, coc.HTTPException):
            return await ctx.send(f"COC API returned {error.message}. "
                                  f"If this continues then please join the support server!")
        else:
            await custom_error_handler(ctx, error)

    @staticmethod
    async def user_clan(ctx, clan_tag=None, position=None):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)

        query_channel = """SELECT clan_tag FROM channel_link WHERE channel_id = $1"""
        fetch_channel = await ctx.bot.db.fetch(query_channel, ctx.channel.id)
        if clan_tag is position is None:
            if not fetch_channel:
                if not fetch:
                    raise DatabaseError()
                else:
                    clan_tag = [n[0] for n in fetch][0]
            else:
                clan_tag = [n[0] for n in fetch_channel][0]
            clan = await ctx.coc.get_clan(clan_tag)
            return clan
        elif clan_tag is not position is None:
            if clan_tag.isdigit() and len(str(clan_tag)) < 3:
                if int(clan_tag) == 0:
                    raise ZeroPositionError()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise WrongPositionError()
                clan = await ctx.coc.get_clan(clan_tag)
                return clan
            elif clan_tag.isdigit() and len(str(clan_tag)) > 13:
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(clan_tag))
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                clan = await ctx.coc.get_clan(clan_tag)
                return clan
            elif clan_tag.startswith('<@') and clan_tag.endswith('>'):
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]))
                except ValueError:
                    raise InvalidArgumentError()
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                clan = await ctx.coc.get_clan(clan_tag)
                return clan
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
                return clan
        else:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]) if clan_tag.startswith('<@') else int(clan_tag))
            except ValueError:
                raise InvalidArgumentError()
            if not fetch:
                raise DetailsNotFoundError()
            else:
                try:
                    clan_tag = [n[0] for n in fetch][int(position) - 1]
                except IndexError:
                    raise DetailsNotFoundError()
            clan = await ctx.coc.get_clan(clan_tag)
            return clan

    async def clan_composition(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        start = time()
        clan_compo, clan_compo_send, emoji, average = {}, '', '', ''
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            if member.town_hall not in clan_compo:
                clan_compo[member.town_hall] = 0
            clan_compo[member.town_hall] += 1
        average_compo = 0
        for x, y in clan_compo.items():
            average_compo += x * y
            average = average_compo / clan.member_count
            if x in [1, 2, 3, 4, 5, 6, 7, 8]:
                emoji = peach_numbers
            if x == 9:
                emoji = black_numbers
            if x == 10:
                emoji = red_numbers
            if x == 11:
                emoji = yellow_numbers
            if x == 12:
                emoji = sky_blue_numbers
            if x == 13:
                emoji = blue_numbers
            if x == 14:
                emoji = light_green_emojis
            clan_compo_send += f"{town_hall_emojis[x]} {emoji[y]} \n"
        end = time()
        try:
            e = discord.Embed(description=f"[{clan.name} - {clan.tag}]({clan.share_link})\n{clan_compo_send}\n"
                                          f"<:members:782927495241662504> {blue_numbers[clan.member_count]} `OF` "
                                          f"<:50:813801189258035210> **`[Average - {average:.2f}]`**",
                              )
            e.set_thumbnail(url=clan.badge.small)
            e.set_footer(text=f"Fetched in {(end - start) * 1000:.2f} ms", icon_url=self.bot.user.avatar_url)
        except KeyError:
            e = discord.Embed(
                description=f"[{clan.name} - {clan.tag}]({clan.share_link})\n\n**Clan is having 0 Clan Members**")
        await message.edit(embed=e)

    @commands.command(aliases=["co", "composition"])
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def compo(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        return await self.clan_composition(ctx, clan)

    async def clan_say(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        clan_compo, clan_compo_send, emoji = {}, '', ''
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            if member.town_hall not in clan_compo:
                clan_compo[member.town_hall] = 0
            clan_compo[member.town_hall] += 1
        for x, y in clan_compo.items():
            if x in [1, 2, 3, 4, 5, 6, 7, 8]:
                emoji = peach_numbers
            if x == 9:
                emoji = black_numbers
            if x == 10:
                emoji = red_numbers
            if x == 11:
                emoji = yellow_numbers
            if x == 12:
                emoji = sky_blue_numbers
            if x == 13:
                emoji = blue_numbers
            if x == 14:
                emoji = light_green_emojis
            clan_compo_send += f"{town_hall_emojis[x]} {emoji[y]}"

        two = ""
        if clan.type == "inviteOnly":
            two = "Invite Only"
        elif clan.type == "open":
            two = "Open"
        elif clan.type == "closed":
            two = "Closed"

        lab = ""
        a = [label.name for label in clan.labels]
        for b in a:
            lab += f"{labels[b]} {b}\n"

        a = clan.war_league.name
        b = cwl_badge[a]

        colour = await clan_embed_colour(clan.level)

        embed = discord.Embed(
            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\n{clan.description}",
            colour=colour)
        embed.add_field(name="**General**",
                        value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                              f"**Clan Type**\n{clan_type_emojis[clan.type]} {two}\n**Clan Location**\n{clan.location}\n"
                              f"**Clan Trophies**\n<:hbt:783285740049006682>{clan.points} <:bbt:783285680750723092>"
                              f"{clan.versus_points}\n**Required Trophies**\n<:hbt:783285740049006682> {clan.required_trophies}\n"
                              f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}**Composition**\n{clan_compo_send}",
                        inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text=f"Total Members = {clan.member_count}/50", icon_url=self.bot.user.avatar_url)
        await message.edit(embed=embed)

    @commands.command(aliases=['c'])
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def clan(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.clan_say(ctx, clan)

    async def players_command(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        embeds = []
        max_embed = 26
        e = discord.Embed(title="", description=f"<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        async for player in clan.get_detailed_members():
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title="",
                                  description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
                embeds.append(e)
            e.description += f'{league[player.league.name]:<} `{player.town_hall:<2} {player.exp_level:<3} {player.name:<15} {player.tag:<11}`\n'
            e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            e.colour = colour
            if clan.member_count <= 25:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=self.bot.user.avatar_url)
            else:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=self.bot.user.avatar_url)
        await message.edit(embed=embeds[0])
        if clan.member_count <= 25:
            return
        else:
            for reaction in self.reactions:
                await message.add_reaction(reaction)
        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == message.id
                                                         and str(r) in self.reactions and u == ctx.author, timeout=80.0)
                if str(reaction) == self.reactions[0]:
                    await message.edit(embed=embeds[0])
                    await message.remove_reaction(reaction, user)
                elif str(reaction) == self.reactions[1]:
                    if clan.member_count <= 25:
                        await message.remove_reaction(reaction, user)
                    else:
                        await message.edit(embed=embeds[1])
                        await message.remove_reaction(reaction, user)
                elif str(reaction) == "<:10:768856818361171968>":
                    break
            except asyncio.TimeoutError:
                return await message.clear_reactions()

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def players(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.players_command(ctx, clan)

    @staticmethod
    async def donation_say(clan):
        colour = await clan_embed_colour(clan.level)
        data = ""
        async for player in clan.get_detailed_members():
            data += f'{player.donations:<7}{player.received:<7}{player.name:<16}\n'

        embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
        embed.description = f"```Don.   Rec.   Name\n{data}```"
        embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        return embed

    @staticmethod
    async def donation_ascending(clan):
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        data = ""
        for player in sorted(players, key=lambda p: p.donations, reverse=False):
            data += f'{player.donations:<7}{player.received:<7}{player.name}\n'

        embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
        embed.description = f"```Don.   Rec.   Name\n{data}```"
        embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        return embed

    @staticmethod
    async def donation_descending(clan):
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        data = ""
        for player in sorted(players, key=lambda p: p.donations, reverse=True):
            data += f'{player.donations:<7}{player.received:<7}{player.name}\n'

        embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
        embed.description = f"```Don.   Rec.   Name\n{data}```"
        embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        return embed

    async def donations_helper(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await self.donation_say(clan)
        await message.edit(embed=data)
        for emoji in ("<:ascending:831803197550100521>", "<:descending:831803230128308224>"):
            await message.add_reaction(emoji)
        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == message.id
                                                         and str(r) in ["<:ascending:831803197550100521>", 
                                                                        "<:descending:831803230128308224>"]
                                                         and u == ctx.author, timeout=80.0)
                if str(reaction) == "<:ascending:831803197550100521>":
                    await message.clear_reactions()
                    data_ascending = await self.donation_ascending(clan)
                    return await message.edit(embed=data_ascending)
                elif str(reaction) == "<:descending:831803230128308224>":
                    await message.clear_reactions()
                    data_descending = await self.donation_descending(clan)
                    return await message.edit(embed=data_descending)
            except asyncio.TimeoutError:
                return await message.clear_reactions()

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def donations(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.donations_helper(ctx, clan)

    async def heroes_command_say(self, ctx, clan):
        embed = discord.Embed(description=f"Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
        msg = await ctx.send(embed=embed)
        colour = await clan_embed_colour(clan.level)
        embeds = []
        max_embed = 28
        e = discord.Embed(title="",
                          description=f"`BK AQ GW RC  TH      Name        `\n")
        embeds.append(e)
        async for player in clan.get_detailed_members():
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
                                  description=f"`BK AQ GW RC  TH      Name        `\n")
                embeds.append(e)
            e.description += f'`{bkl:<3}{aql:<3}{gwl:<3}{rcl:<4}{player.town_hall:<3}{player.name:<17}`\n'
            e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            e.colour = colour
            if clan.member_count <= 25:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=self.bot.user.avatar_url)
            else:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=self.bot.user.avatar_url)
        await msg.edit(embed=embeds[0])
        if clan.member_count <= 25:
            return
        else:
            for reaction in self.reactions:
                await msg.add_reaction(reaction)
        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add",
                                                         check=lambda r, u: r.message.id == msg.id and str(
                                                             r) in self.reactions and u == ctx.author, timeout=80.0)
                if str(reaction) == self.reactions[0]:
                    await msg.edit(embed=embeds[0])
                    await msg.remove_reaction(reaction, user)
                elif str(reaction) == self.reactions[1]:
                    if clan.member_count <= 25:
                        await msg.remove_reaction(reaction, user)
                    else:
                        await msg.edit(embed=embeds[1])
                        await msg.remove_reaction(reaction, user)
                elif str(reaction) == "<:10:768856818361171968>":
                    break
            except asyncio.TimeoutError:
                return await msg.clear_reactions()

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def heroes(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.heroes_command_say(ctx, clan)

    async def trophies_say(self, ctx, clan):
        embed = discord.Embed(description=f"Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
        msg = await ctx.send(embed=embed)
        e = ""
        i = 00
        colour = await clan_embed_colour(clan.level)
        async for player in clan.get_detailed_members():
            i += 0o1
            name = player.name
            attack_win = player.attack_wins
            defense_win = player.defense_wins
            e += f'{i:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n'
        embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```', colour=colour,
                              timestamp=datetime.utcnow())
        embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
        embed.set_footer(icon_url=self.bot.user.avatar_url, text=f"Total Members - {clan.member_count}")
        await msg.edit(embed=embed)

    @commands.command()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def trophies(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.trophies_say(ctx, clan)

    @commands.command()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def badge(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        color = await clan_embed_colour(clan.level)
        embed = discord.Embed(title=f"{clan.name} - {clan.tag}", color=color)
        embed.set_image(url=clan.badge.url)
        await ctx.send(embed=embed)

    @commands.group()
    async def super(self, ctx):
        if ctx.invoked_subcommand is None:
            await ctx.send(f"The correct way to run this command is **{ctx.prefix}super troops ClanTag**")

    @staticmethod
    async def super_troops_say(ctx, clan):
        embed = discord.Embed(description=f"Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
        msg = await ctx.send(embed=embed)
        colour = await clan_embed_colour(clan.level)
        super_barbarian = ""
        super_archer = ""
        super_giant = ""
        super_goblin = ""
        super_wall_breaker = ""
        super_wizard = ""
        inferno_dragon = ""
        super_minion = ""
        super_valkyrie = ""
        super_witch = ""
        ice_hound = ""
        async for member in clan.get_detailed_members():
            for troop in member.troops:
                if troop.is_active:
                    if troop.name == "Super Archer":
                        super_archer += f"{member.name}\n"
                    if troop.name == "Super Barbarian":
                        super_barbarian += f"{member.name}\n"
                    if troop.name == "Super Giant":
                        super_giant += f"{member.name}\n"
                    if troop.name == "Sneaky Goblin":
                        super_goblin += f"{member.name}\n"
                    if troop.name == "Ice Hound":
                        ice_hound += f"{member.name}\n"
                    if troop.name == "Inferno Dragon":
                        inferno_dragon += f"{member.name}\n"
                    if troop.name == "Super Minion":
                        super_minion += f"{member.name}\n"
                    if troop.name == "Super Valkyrie":
                        super_valkyrie += f"{member.name}\n"
                    if troop.name == "Super Wall Breaker":
                        super_wall_breaker += f"{member.name}\n"
                    if troop.name == "Super Witch":
                        super_witch += f"{member.name}\n"
                    if troop.name == "Super Wizard":
                        super_wizard += f"{member.name}\n"
        fields = [("<:superbarb:833578104828067860> Super Barbarian", super_barbarian, False),
                  ("<:superarch:833578104689393715> Super Archer", super_archer, False),
                  ("<:supergiant:833578104865292308> Super Giant", super_giant, False),
                  ("<:supergob:833578104706170881> Sneaky Goblin", super_goblin, False),
                  ("<:superwb:833578104651120680> Super Wall Breaker", super_wall_breaker, False),
                  ("<:superwizard:833578104798576660> Super Wizard", super_wizard, False),
                  ("<:superinferno:833578104458838037> Inferno Dragon", inferno_dragon, False),
                  ("<:superminion:833578104789663784> Super Minion", super_minion, False),
                  ("<:supervalk:833578104785600512> Super Valkyrie", super_valkyrie, False),
                  ("<:superwitch:833578104344805397> Super Witch", super_witch, False),
                  ("<:superwizard:833578104798576660> Ice Hound", ice_hound, False)]

        embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
        embed.set_author(name=clan.name, icon_url=clan.badge.url)
        for name, value, inline in fields:
            if len(value) == 0:
                continue
            embed.add_field(name=name, value=f"```\n{value}```", inline=inline)
        await msg.edit(embed=embed)

    @super.command()
    async def troops(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        await self.super_troops_say(ctx, clan)


def setup(bot):
    bot.add_cog(Clan(bot))
