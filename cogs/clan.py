import asyncio
from datetime import datetime
from time import time

import coc
import discord
from discord.ext import commands

from cogs.utils import checks
from cogs.utils import emojis, converters
from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import super_troops_board


# noinspection SpellCheckingInspection,PyBroadException
class Clan(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.reactions = ["<:backward:830474679411933216>", "<:forward:830474647463002162>"]

    @staticmethod
    def composition_format(town_hall: int, value: int) -> str:
        emojis_config = {9: emojis.black_numbers, 10: emojis.red_numbers, 11: emojis.yellow_numbers,
                         12: emojis.sky_blue_numbers, 13: emojis.blue_numbers, 14: emojis.light_green_emojis}

        emoji = emojis_config.get(town_hall, emojis.peach_numbers)
        composition_message = f'{emojis.town_hall_emojis[town_hall]} {emoji[value]}'
        return composition_message

    async def clan_composition(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
        message = await ctx.send(embed=embed)
        start = time()
        clan_compo, clan_compo_send, average = {}, '', ''
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            if member.town_hall not in clan_compo:
                clan_compo[member.town_hall] = 0
            clan_compo[member.town_hall] += 1

        average_compo = 0
        for town_hall, value in clan_compo.items():
            clan_compo_send += f'{self.composition_format(town_hall, value)}\n'
            average_compo += town_hall * value
            average = average_compo / clan.member_count
        end = time()
        embed = discord.Embed()
        embed.title = f'{clan.name}({clan.tag})'
        embed.url = clan.share_link
        embed.set_thumbnail(url=clan.badge.small)

        try:
            embed.description = f"{clan_compo_send}\n<:members:782927495241662504> " \
                                f"{emojis.blue_numbers[clan.member_count]} `OF` <:50:813801189258035210> " \
                                f"**`[Average - {average:.2f}]`**"
            embed.set_footer(text=f"Fetched in {(end - start) * 1000:.2f} ms", icon_url=self.bot.user.avatar_url)
        except KeyError:
            embed.description = 'Clan is having 0 members!'
        await message.edit(embed=embed)

    @commands.command(aliases=["co", "composition"])
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def compo(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        return await self.clan_composition(ctx, clan)

    async def clan_say(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        clan_compo, clan_compo_send = {}, ''
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            if member.town_hall not in clan_compo:
                clan_compo[member.town_hall] = 0
            clan_compo[member.town_hall] += 1
        for town_hall, value in clan_compo.items():
            clan_compo_send += f'{self.composition_format(town_hall, value)}\n'

        clan_type = ""
        if clan.type == "inviteOnly":
            clan_type = "Invite Only"
        elif clan.type == "open":
            clan_type = "Open"
        elif clan.type == "closed":
            clan_type = "Closed"

        colour = await clan_embed_colour(clan.level)

        embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
        embed.title = f'{clan.name}({clan.tag})'
        embed.url = clan.share_link

        if clan.description:
            embed.description = f'{clan.description}'
        embed.add_field(name="__General__",
                        value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                              f"**Clan Type**\n{emojis.clan_type_emojis[clan.type]} {clan_type}\n**Clan Location**\n"
                              f"{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points} "
                              f"<:bbt:783285680750723092> {clan.versus_points}\n**Required Trophies**\n"
                              f"<:hbt:783285740049006682> {clan.required_trophies}\n**Clan War League**\n"
                              f"{emojis.cwl_badge[clan.war_league.name]} {clan.war_league.name}",
                        inline=False)
        if clan.labels:
            labels = ""
            for label in clan.labels:
                labels += f"{emojis.labels[label.name]} {label.name}\n"
            embed.add_field(name='__Clan Labels__', value=labels, inline=False)
        if clan.member_count > 0:
            embed.add_field(name='__Composition__', value=f"\u200b{clan_compo_send}", inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text=f"Total Members: {clan.member_count}/50", icon_url=self.bot.user.avatar_url)
        await message.edit(embed=embed)

    @commands.command(aliases=['c'])
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def clan(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        await self.clan_say(ctx, clan)

    async def players_command(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        embeds = []
        max_embed = 26
        e = discord.Embed(title="", description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        async for player in clan.get_detailed_members():
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title="",
                                  description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
                embeds.append(e)
            e.description += f'{emojis.league[player.league.name]:<} `{player.town_hall:<2} {player.exp_level:<3} ' \
                             f'{player.name:<15} {player.tag:<11}`\n'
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

        def check(reaction, user) -> bool:
            if reaction.message.id == message.id and str(reaction) in self.reactions and user == ctx.author:
                return True
            return False

        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=300.0)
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
                try:
                    await message.clear_reactions()
                except:
                    pass
                finally:
                    break

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def players(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        await self.players_command(ctx, clan)

    # @staticmethod
    # async def donation_say(clan):
    #     colour = await clan_embed_colour(clan.level)
    #     data = ""
    #     async for player in clan.get_detailed_members():
    #         data += f'{player.donations:<7}{player.received:<7}{player.name:<16}\n'

    #     embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    #     embed.description = f"```Don.   Rec.   Name\n{data}```"
    #     embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
    #     return embed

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
        data = await self.donation_descending(clan)
        await message.edit(embed=data)
        react = "<:ascending:831803197550100521>"
        await message.add_reaction(react)

        def check(r, u) -> bool:
            if r.message.id == message.id and str(r) == react and u == ctx.author:
                return True
            return False

        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=300.0)
                if str(reaction) == "<:ascending:831803197550100521>" and user == ctx.author:
                    await message.clear_reactions()
                    data_ascending = await self.donation_ascending(clan)
                    return await message.edit(embed=data_ascending)
            except asyncio.TimeoutError:
                try:
                    await message.clear_reactions()
                except:
                    pass
                finally:
                    break

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def donations(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        await self.donations_helper(ctx, clan)

    async def heroes_command_say(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
        msg = await ctx.send(embed=embed)
        colour = await clan_embed_colour(clan.level)
        embeds = []
        max_embed = 26
        e = discord.Embed(title="",
                          description="`BK AQ GW RC  TH      Name        `\n")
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
                                  description="`BK AQ GW RC  TH      Name        `\n")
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

        def check(reaction, user) -> bool:
            if reaction.message.id == msg.id and str(reaction) in self.reactions and user == ctx.author:
                return True
            return False

        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=300.0)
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
                try:
                    await msg.clear_reactions()
                except:
                    pass
                finally:
                    break

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def heroes(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        await self.heroes_command_say(ctx, clan)

    async def trophies_say(self, ctx, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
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
    async def trophies(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        await self.trophies_say(ctx, clan)

    @commands.command()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def badge(self, ctx, clan_tag: converters.ClanConverter = None):
        clan = await converters.ClanConverter().convert(ctx, clan_tag)
        color = await clan_embed_colour(clan.level)
        embed = discord.Embed(title=f"{clan.name} - {clan.tag}", color=color)
        embed.set_image(url=clan.badge.url)
        await ctx.send(embed=embed)

    @commands.group(invoke_without_command=True)
    async def super(self, ctx):
        await ctx.send(f"The correct way to run this command is **{ctx.prefix}super troops ClanTag**")

    @super.command()
    async def troops(self, ctx, clan_tag=None, pos=None):
        clan = await self.user_clan(ctx, clan_tag, pos)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0x2fa5c6)
        msg = await ctx.send(embed=embed)
        data = await super_troops_board(clan)
        await msg.edit(embed=data)


class Summary(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    @commands.cooldown(1, 600, commands.BucketType.user)
    async def summary(self, ctx):
        e = discord.Embed(title=f"Command(s) Available for {ctx.prefix}summary are:\n",
                          description=f"• `{ctx.prefix}summary donations `\n\n"
                                      f"Run **{ctx.prefix}help clan** for more help.",
                          colour=0x00afff)
        await ctx.send(embed=e)

    @summary.command()
    async def donations(self, ctx):
        query = """SELECT clan_tag FROM clan_ver_conf WHERE guild_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            raise commands.BadArgument('No clan is linked to this server. Please run any setup command to link first.')

        total_data = []
        clans = []
        async for clan in ctx.bot.coc.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            if clan.member_count == 0:
                continue
            clans.append(clan.name)
            async for player in clan.get_detailed_members():
                query = """SELECT player_tag, SUM(donations) AS "don", SUM(receives) AS "rec" FROM donation_records
                           WHERE clan_tag = $1 GROUP BY player_tag"""
                fetch = await ctx.db.fetch(query, clan.tag)
                saved_donations = {n['player_tag']: {'don': n['don'], 'rec': n['rec']} for n in fetch}
                data = saved_donations.get(player.tag)
                donation = data['don'] + player.donations if data is not None else player.donations
                receive = data['rec'] + player.received if data is not None else player.received
                total_data.append((donation, receive, player.name, clan.name))
            await asyncio.sleep(0.01)

        top_donaters = sorted(total_data, key=lambda x: x[0], reverse=True)[:10]
        top_receivers = sorted(total_data, key=lambda x: x[1], reverse=True)[:10]

        embed = discord.Embed(title='Donation/Receive Summary Of All Clans Linked')
        embed.description = f'Total Clans Linked: `{len(clans)}`\n' \
                            f'Season Started On: `{coc.utils.get_season_start().strftime("%d %b %Y")}`\n' \
                            f'Season Ends On: `{coc.utils.get_season_end().strftime("%d %b %Y")}`'
        if top_donaters:
            data = ''
            for idx, details in enumerate(top_donaters):
                data += f'{emojis.green_numbers[idx + 1]} `{details[0]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n'
            embed.add_field(name='Top 10 Donations', value=data, inline=False)
        if top_receivers:
            data = ''
            for idx, details in enumerate(top_receivers):
                data += f'{emojis.orange_numbers[idx + 1]} `{details[1]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n'
            embed.add_field(name='Top 10 Receives', value=data, inline=False)
        await ctx.send(embed=embed)
        total_data.clear()


def setup(bot):
    bot.add_cog(Clan(bot))
    bot.add_cog(Summary(bot))
