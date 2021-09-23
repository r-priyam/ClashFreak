from __future__ import annotations

import asyncio
import contextlib
import random
from itertools import repeat
from typing import Optional

import coc
import discord
from discord.ext import commands

from cogs.admin import TabularData
from cogs.utils import checks, converters, emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.slash_converters import UserClan
from cogs.utils.tasks_helper import super_troops_board


async def players_data(clan):
    colour = await clan_embed_colour(clan.level)
    e = discord.Embed(description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n", colour=colour)
    if clan.badge:
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
    async for player in clan.get_detailed_members():
        e.description += (
            f"{emojis.league[player.league.name]:<} `{player.town_hall:<2} {player.exp_level:<3} "
            f"{player.name:<15} {player.tag:<11}`\n"
        )
    return e


def composition_format(town_hall: int, value: int) -> str:
    emojis_config = {
        9: emojis.black_numbers,
        10: emojis.red_numbers,
        11: emojis.yellow_numbers,
        12: emojis.sky_blue_numbers,
        13: emojis.blue_numbers,
        14: emojis.light_green_emojis,
    }

    emoji = emojis_config.get(town_hall, emojis.peach_numbers)
    return f"{emojis.town_hall_emojis[town_hall]} {emoji[value]}"


class ClanView(discord.ui.View):
    def __init__(self, ctx, info, players):
        super().__init__(timeout=300)
        self.ctx: commands.Context = ctx
        self.message: Optional[discord.Message] = None
        self.info: Optional[discord.Embed] = info
        self.players: Optional[discord.Embed] = players

    async def on_timeout(self) -> None:
        if self.message:
            with contextlib.suppress(discord.HTTPException):
                await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id in (*self.ctx.bot.owner_ids, self.ctx.author.id):
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Clan Info", style=discord.ButtonStyle.gray, emoji="\N{INFORMATION SOURCE}")
    async def player_info(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.info)

    @discord.ui.button(label="Players", style=discord.ButtonStyle.gray, emoji="<:member:836318997154627674>")
    async def player_clan(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.players)

    @classmethod
    async def send_message(cls, ctx, info, players):
        self = cls(ctx, info, players)
        if ctx.command_type != "slash":
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
            msg = await ctx.send(embed=embed)
            self.message = await msg.edit(embed=info, view=self)
            return self

        self.message = await ctx.send(embed=info, view=self)
        return self


class DonationView(discord.ui.View):
    def __init__(self, ctx, default, ascending, descending):
        super().__init__(timeout=300)
        self.ctx: commands.Context = ctx
        self.message: Optional[discord.Message] = None
        self.default: Optional[discord.Embed] = default
        self.ascending: Optional[discord.Embed] = ascending
        self.descending: Optional[discord.Embed] = descending

    async def on_timeout(self) -> None:
        if self.message:
            with contextlib.suppress(discord.HTTPException):
                await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id in (*self.ctx.bot.owner_ids, self.ctx.author.id):
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Default", style=discord.ButtonStyle.gray)
    async def player_info(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.default)

    @discord.ui.button(label="Ascending", style=discord.ButtonStyle.gray)
    async def player_clan(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.ascending)

    @discord.ui.button(label="Descending", style=discord.ButtonStyle.gray)
    async def player_troops(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.descending)

    @classmethod
    async def send_message(cls, ctx, default, ascending, descending):
        self = cls(ctx, default, ascending, descending)
        if ctx.command_type != "slash":
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
            msg = await ctx.send(embed=embed)
            self.message = await msg.edit(embed=descending, view=self)
            return self

        self.message = await ctx.send(embed=descending, view=self)
        return self


class Clan(commands.Cog):
    """Clan related commands.

    **`{prefix}badge`**
    Gives the clan badge in the high quality image format

    **`{prefix}clan`**
    Tells you the clan general information including the clan composition(roster)

    **`{prefix}compo`**
    Gives the clan current Town Hall roster in the embed format with the average count

    **`{prefix}donations`**
    Tells you about the clan members donations/receives

    **`{prefix}heroes`**
    Tells you about the heroes levels of clan members

    **`{prefix}players`**
    Gives you a embed list of clan members with their league badge, town hall and tag

    **`{prefix}trophies`**
    Tells you about the clan members current trophies with attack/defence wins

    **`{prefix}super troops`**
    Get a list of clan players with active super troops

    **`{prefix}summary donations`**
    Gives the top 10 donator/receiver for all the clans linked in a server.
    """

    def __init__(self, bot):
        self.bot = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="clans", id=880316089165295647)

    @commands.command(aliases=["co", "composition"])
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def compo(self, ctx, *args):
        """Gives the clan current Town Hall roster in the embed format with the average count.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}compo`
        <:02:813801187992141824>`{prefix}compo #2RUYVJVU`
        <:03:813801187882172466>`{prefix}compo Nick_`
        <:04:813801188809375764>`{prefix}compo @Nick_#8044`
        <:05:813801189417156638>`{prefix}compo 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        async def clan_compo(clan):
            clan_compo, clan_compo_send, average = {}, "", ""
            players = await clan.get_detailed_members().flatten()  # type: ignore
            for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
                if member.town_hall not in clan_compo:
                    clan_compo[member.town_hall] = 0
                clan_compo[member.town_hall] += 1

            average_compo = 0
            for town_hall, value in clan_compo.items():
                clan_compo_send += f"{composition_format(town_hall, value)}\n"
                average_compo += town_hall * value
                average = average_compo / clan.member_count

            embed = discord.Embed()
            embed.title = f"{clan.name}({clan.tag})"
            embed.url = clan.share_link
            if clan.badge:
                embed.set_thumbnail(url=clan.badge.small)

            try:
                embed.description = (
                    f"{clan_compo_send}\n<:members:782927495241662504> "
                    f"{emojis.blue_numbers[clan.member_count]} `OF` <:50:813801189258035210> "
                    f"**`[Average - {average:.2f}]`**"
                )
            except KeyError:
                embed.description = "Clan is having 0 members!"
            return embed

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
            message = await ctx.send(embed=embed)
            await message.edit(embed=await clan_compo(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ctx.send(embed=await clan_compo(clan))

    @commands.command(aliases=["c"])
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def clan(self, ctx, *args):
        """Tells you the clan general information including the clan composition(roster).

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}clan`
        <:02:813801187992141824>`{prefix}clan #2RUYVJVU`
        <:03:813801187882172466>`{prefix}clan Nick_`
        <:04:813801188809375764>`{prefix}clan @Nick_#8044`
        <:05:813801189417156638>`{prefix}clan 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        async def clan_data(clan):
            clan_compo, clan_compo_send = {}, ""
            players = await clan.get_detailed_members().flatten()
            for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
                if member.town_hall not in clan_compo:
                    clan_compo[member.town_hall] = 0
                clan_compo[member.town_hall] += 1
            for town_hall, value in clan_compo.items():

                clan_compo_send += f"{composition_format(town_hall, value)}\n"

            clan_type = "Closed" if clan.type == "closed" else "Invite Only" if clan.type == "inviteOnly" else "Open"
            colour = await clan_embed_colour(clan.level)

            embed = discord.Embed(colour=colour, timestamp=discord.utils.utcnow())
            embed.title = f"{clan.name}({clan.tag})"
            embed.url = clan.share_link

            if clan.description:
                embed.description = clan.description
            embed.add_field(
                name="__General__",
                value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                f"**Clan Type**\n{emojis.clan_type_emojis[clan.type]} {clan_type}\n**Clan Location**\n"
                f"{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points} "
                f"<:bbt:783285680750723092> {clan.versus_points}\n**Required Trophies**\n"
                f"<:hbt:783285740049006682> {clan.required_trophies}\n**Clan War League**\n"
                f"{emojis.cwl_badge[clan.war_league.name]} {clan.war_league.name}",
                inline=False,
            )
            if clan.labels:
                labels = "".join(f"{emojis.labels[label.name]} {label.name}\n" for label in clan.labels)
                embed.add_field(name="__Clan Labels__", value=labels, inline=False)
            if clan.member_count > 0:
                embed.add_field(name="__Composition__", value=f"\u200b{clan_compo_send}", inline=False)
            embed.set_thumbnail(url=clan.badge.small)
            embed.set_footer(text=f"Total Members: {clan.member_count}/50", icon_url=self.bot.user.display_avatar.url)
            return embed

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            await ClanView.send_message(ctx, await clan_data(clan), await players_data(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ClanView.send_message(ctx, await clan_data(clan), await players_data(clan))

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def players(self, ctx, *args):
        """Gives you a embed list of clan members with their league badge, town hall and tag.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}players`
        <:02:813801187992141824>`{prefix}players #2RUYVJVU`
        <:03:813801187882172466>`{prefix}players Nick_`
        <:04:813801188809375764>`{prefix}players @Nick_#8044`
        <:05:813801189417156638>`{prefix}players 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
            message = await ctx.send(embed=embed)
            await message.edit(embed=await players_data(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ctx.send(embed=await players_data(clan))

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def donations(self, ctx, *args):
        """Tells you about the clan members donations/receives.
        React on the bot emoji reaction to get it in ascending order.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}donations`
        <:02:813801187992141824>`{prefix}donations #2RUYVJVU`
        <:03:813801187882172466>`{prefix}donations Nick_`
        <:04:813801188809375764>`{prefix}donations @Nick_#8044`
        <:05:813801189417156638>`{prefix}donations 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
        else:
            clan = await UserClan.convert(ctx, args[0])

        colour = await clan_embed_colour(clan.level)  # type: ignore
        players = await clan.get_detailed_members().flatten()  # type: ignore

        async def default(clan):
            data = ""
            async for player in clan.get_detailed_members():
                data += f"{player.donations:<7}{player.received:<7}{player.name:<16}\n"

            embed = discord.Embed(colour=colour)
            embed.description = f"```Don.   Rec.   Name\n{data}```"
            embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            return embed

        def donations_sorter(clan, reverse=False):
            data = ""
            total_donations = 0
            total_receives = 0
            for player in sorted(players, key=lambda p: p.donations, reverse=reverse):
                total_donations += player.donations
                total_receives += player.received
                data += f"{player.donations:<7}{player.received:<7}{player.name}\n"

            embed = discord.Embed(colour=colour)
            embed.description = f"```Don.   Rec.   Name\n{data}```"
            embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            embed.set_footer(text=f"Total Donations: {total_donations} | Total Receives: {total_receives}")
            return embed

        await DonationView.send_message(ctx, await default(clan), donations_sorter(clan), donations_sorter(clan, True))

    @commands.command()
    @checks.bot_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def heroes(self, ctx, *args):
        """Tells you about the heroes levels of clan members.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}heroes`
        <:02:813801187992141824>`{prefix}heroes #2RUYVJVU`
        <:03:813801187882172466>`{prefix}heroes Nick_`
        <:04:813801188809375764>`{prefix}heroes @Nick_#8044`
        <:05:813801189417156638>`{prefix}heroes 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        async def heroes_data(clan):
            colour = await clan_embed_colour(clan.level)
            e = discord.Embed(description="`BK AQ GW RC  TH      Name        `\n", colour=colour)
            if clan.badge:
                e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            async for player in clan.get_detailed_members():
                barbarian_king = player.get_hero("Barbarian King")
                archer_queen = player.get_hero("Archer Queen")
                grand_warden = player.get_hero("Grand Warden")
                royal_champion = player.get_hero("Royal Champion")

                bk_level = "-" if barbarian_king is None else barbarian_king.level
                aq_level = "-" if archer_queen is None else archer_queen.level
                gw_level = "-" if grand_warden is None else grand_warden.level
                rc_level = "-" if royal_champion is None else royal_champion.level

                e.description += (
                    f"`{bk_level:<3}{aq_level:<3}{gw_level:<3}{rc_level:<4}{player.town_hall:<3}"
                    f"{player.name:<17}`\n"
                )
                return e

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
            message = await ctx.send(embed=embed)
            await message.edit(embed=await heroes_data(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ctx.send(embed=await heroes_data(clan))

    @commands.command()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def trophies(self, ctx, *args):
        """Tells you about the clan members current trophies with attack/defence wins.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}trophies`
        <:02:813801187992141824>`{prefix}trophies #2RUYVJVU`
        <:03:813801187882172466>`{prefix}trophies Nick_`
        <:04:813801188809375764>`{prefix}trophies @Nick_#8044`
        <:05:813801189417156638>`{prefix}trophies 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        async def trophies_data(clan):
            data = ""
            colour = await clan_embed_colour(clan.level)
            players = await clan.get_detailed_members().flatten()  # type: ignore
            for position, player in enumerate(players):
                name = player.name
                attack_win = player.attack_wins
                defense_win = player.defense_wins
                data += f"{position + 1:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n"
            embed = discord.Embed(
                description=f"```#️⃣  🏆  AW   DW    In Game Name\n{data}```",
                colour=colour,
                timestamp=discord.utils.utcnow(),
            )
            if clan.badge:
                embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
            embed.set_footer(icon_url=self.bot.user.display_avatar.url, text=f"Total Members - {clan.member_count}")
            return embed

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
            message = await ctx.send(embed=embed)
            await message.edit(embed=await trophies_data(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ctx.send(embed=await trophies_data(clan))

    @commands.command()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def badge(self, ctx, *args):
        """Gives the clan badge in the high quality image format.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}badge`
        <:02:813801187992141824>`{prefix}badge #2RUYVJVU`
        <:03:813801187882172466>`{prefix}badge Nick_`
        <:04:813801188809375764>`{prefix}badge @Nick_#8044`
        <:05:813801189417156638>`{prefix}badge 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        def badge_image(clan):
            embed = discord.Embed(title=f"{clan.name} - {clan.tag}")
            if clan.badge:
                embed.set_image(url=clan.badge.url)
            return embed

        if ctx.command_type != "slash":
            clan = await converters.UserClanConverter().convert(ctx, *args)
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
            message = await ctx.send(embed=embed)
            await message.edit(embed=badge_image(clan))
            return

        clan = await UserClan.convert(ctx, args[0])
        await ctx.send(embed=badge_image(clan))

    @commands.group()
    async def super(self, ctx):
        """Tells you about the active super troops of clan members."""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("super troops")

    @super.command()
    async def troops(self, ctx, *args):
        """Tells you about the active super troops of clan members.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}super troops`
        <:02:813801187992141824>`{prefix}super troops #2RUYVJVU`
        <:03:813801187882172466>`{prefix}super troops Nick_`
        <:04:813801188809375764>`{prefix}super troops @Nick_#8044`
        <:05:813801189417156638>`{prefix}super troops 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        clan = await converters.UserClanConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0x2FA5C6)
        msg = await ctx.send(embed=embed)
        data = await super_troops_board(clan)
        await msg.edit(embed=data)

    @commands.group()
    async def summary(self, ctx):
        """All commands related to summary"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("summary")

    @summary.command(name="donations")
    @commands.cooldown(1, 300, commands.BucketType.user)
    async def _donations(self, ctx):
        """Gives the top 10 donator/receiver for all the clans linked
        in a server.

        **Arguments**
        :red_envelope: **No required argument.**

        **Example**
        :small_blue_diamond: `{prefix}summary donations`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        query = """SELECT clan_tag FROM clan_ver_conf WHERE guild_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            raise commands.BadArgument("No clan is linked to this server. Please run any setup command to link first.")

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
                saved_donations = {n["player_tag"]: {"don": n["don"], "rec": n["rec"]} for n in fetch}
                data = saved_donations.get(player.tag)
                donation = data["don"] + player.donations if data is not None else player.donations
                receive = data["rec"] + player.received if data is not None else player.received
                total_data.append((donation, receive, player.name, clan.name))
            await asyncio.sleep(0.01)

        top_donor = sorted(total_data, key=lambda x: x[0], reverse=True)[:10]
        top_receivers = sorted(total_data, key=lambda x: x[1], reverse=True)[:10]

        embed = discord.Embed(title="Donation/Receive Summary Of All Clans Linked")
        embed.description = (
            f"Total Clans Linked: `{len(clans)}`\n"
            f'Season Started On: `{coc.utils.get_season_start().strftime("%d %b %Y")}`\n'
            f'Season Ends On: `{coc.utils.get_season_end().strftime("%d %b %Y")}`'
        )
        if top_donor:
            data = ""
            for idx, details in enumerate(top_donor):
                data += f"{emojis.green_numbers[idx + 1]} `{details[0]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n"
            embed.add_field(name="Top 10 Donations", value=data, inline=False)
        if top_receivers:
            data = ""
            for idx, details in enumerate(top_receivers):
                data += f"{emojis.orange_numbers[idx + 1]} `{details[1]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n"
            embed.add_field(name="Top 10 Receives", value=data, inline=False)
        await ctx.send(embed=embed)
        total_data.clear()

    # Some custom commands for one person. Didn't had any reason to decline so i implemented. No harm
    @staticmethod
    def calculate_point(donations):
        points = 0
        if donations < 1500:
            points = 0
        elif donations > 1499 and donations < 4500:
            points = (donations - 500) // 1000
        elif donations > 4499 and donations < 16500:
            points = ((donations - 500) // 2000) + 2
        return points

    async def donation_data(self, ctx):
        donation_data = []
        clan = await converters.UserClanConverter().convert(ctx, "#2PG9CGRP2")
        players = await clan.get_detailed_members().flatten()  # type: ignore
        query = """SELECT player_tag, SUM(donations) AS "don", SUM(receives) AS "rec" FROM donation_records WHERE
                   clan_tag = $1 GROUP BY player_tag"""
        for player in players:
            fetch = await ctx.db.fetch(query, clan.tag)  # type: ignore
            saved_donations = {n["player_tag"]: {"don": n["don"], "rec": n["rec"]} for n in fetch}
            data = saved_donations.get(player.tag, {"don": 0, "rec": 0})
            donation = player.donations + data["don"]
            donation_data.append((player.name, self.calculate_point(donation)))
        return donation_data

    @commands.group(hidden=True, invoke_without_command=True)
    @commands.check(lambda ctx: ctx.guild.id in (762636759997349888, 761282970983596072))  # type: ignore
    async def giveaway(self, ctx):
        data = await self.donation_data(ctx)
        final_data = []
        for x in data:
            if x[1] > 0:
                await ctx.send(x[1])
                d = list(repeat(x[0], int(x[1])))
                final_data.extend([d])
        await ctx.send(final_data)
        shuffled = random.shuffle(final_data)
        winner = random.randint(0, len(shuffled) - 1)  # type: ignore
        await ctx.send(f"Winner is: {shuffled[winner]}")  # type: ignore

    @giveaway.command(hidden=True)
    @commands.cooldown(2, 60 * 60 * 3, commands.BucketType.guild)
    @commands.check(lambda ctx: ctx.guild.id in (762636759997349888, 761282970983596072))  # type: ignore
    async def points(self, ctx):
        data = await self.donation_data(ctx)
        table = TabularData()
        data.sort(key=lambda x: x[1], reverse=True)
        table.set_columns(["Name", "Points"])
        table.add_rows([x[0], x[1]] for x in data)
        await ctx.send(f"```\n{table.render()}```")


def setup(bot):
    bot.add_cog(Clan(bot))
