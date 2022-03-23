from __future__ import annotations

import asyncio
import contextlib
from typing import Optional

import coc
import discord
from discord import app_commands
from discord.ext import commands

from bot import ClashFreak
from cogs.admin import TabularData
from cogs.utils import checks, converters, emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import super_troops_board


async def players_data(clan):
    colour = clan_embed_colour(clan.level)
    e = discord.Embed(description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n", colour=colour)
    if clan.badge:
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
    async for player in clan.get_detailed_members():
        e.description += (
            f"{emojis.league[player.league.name]:<} `{player.town_hall:<2} {player.exp_level:<3} "
            f"{player.name:<15} {player.tag:<11}`\n"  # type: ignore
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
    def __init__(self, interaction: discord.Interaction, clan_info: discord.Embed, clan_members: discord.Embed):
        super().__init__(timeout=300)
        self.interaction = interaction
        self.clan_info = clan_info
        self.clan_members = clan_members

    async def on_timeout(self) -> None:
        with contextlib.suppress(discord.HTTPException):
            assert self.interaction.message
            await self.interaction.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.interaction.user.id:
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Clan Info", style=discord.ButtonStyle.gray, emoji="\N{INFORMATION SOURCE}")
    async def _clan_info(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.clan_info)

    @discord.ui.button(label="Clan Members", style=discord.ButtonStyle.gray, emoji="<:member:836318997154627674>")
    async def _clan_members(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.clan_members)

    @classmethod
    async def send_message(
        cls, interaction: discord.Interaction, clan_info: discord.Embed, clan_members: discord.Embed
    ):
        self = cls(interaction, clan_info, clan_members)
        await interaction.edit_original_message(embed=clan_info, view=self)
        return self


class DonationView(discord.ui.View):
    def __init__(
        self,
        interaction: discord.Interaction,
        donation_info: discord.Embed,
        ascending_info: discord.Embed,
        descending_info: discord.Embed,
    ):
        super().__init__(timeout=300)
        self.interaction = interaction
        self.donation_info = donation_info
        self.ascending_info = ascending_info
        self.descending_info = descending_info

    async def on_timeout(self) -> None:
        with contextlib.suppress(discord.HTTPException):
            assert self.interaction.message
            await self.interaction.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.interaction.user.id:
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Default", style=discord.ButtonStyle.gray)
    async def default(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.donation_info)

    @discord.ui.button(label="Ascending", style=discord.ButtonStyle.gray)
    async def ascending(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.ascending_info)

    @discord.ui.button(label="Descending", style=discord.ButtonStyle.gray)
    async def descending(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.descending_info)

    @classmethod
    async def send_message(
        cls,
        interaction: discord.Interaction,
        donation_info: discord.Embed,
        ascending_info: discord.Embed,
        descending_info: discord.Embed,
    ):
        self = cls(interaction, donation_info, ascending_info, descending_info)
        await interaction.edit_original_message(embed=donation_info, view=self)
        return self


class ClanAppCommands(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot

    async def parse_command_args(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if (None, None, None) == (tag, position, member):
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a clan first to run this command without arguments.')

            return fetch["tag"]

        if position:
            if position < 0 or position == 0:
                raise commands.BadArgument('Position must be greater than `0`')

            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a clan first to run this command without arguments.')

            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError as e:
                raise commands.BadArgument('Position is out of range.') from e
            else:
                return player_tag

        if tag:
            return tag
        if member:
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a clan first to run this command without arguments.')

            return fetch["tag"]

    async def get_clan(self, interaction: discord.Interaction, clan_tag: str) -> Optional[coc.Clan]:
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await interaction.edit_original_message(content="Clan not found for the tag provided.")
            return
        else:
            return clan

    @app_commands.command(description="Gives the clan current townhall composition with the average count")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def compo(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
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

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await interaction.edit_original_message(embed=await clan_compo(clan))

    @app_commands.command(description="Gives the clan general information including the clan composition")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def clan(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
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
            colour = clan_embed_colour(clan.level)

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

            embed.set_footer(text=f"Total Members: {clan.member_count}/50", icon_url=self.bot.user.display_avatar.url)  # type: ignore
            return embed

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await ClanView.send_message(interaction, await clan_data(clan), await players_data(clan))

    @app_commands.command(description="Gives embed list of clan members with their league badge, townhall and tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def players(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await interaction.edit_original_message(embed=await players_data(clan))

    @app_commands.command(description="Tells you about the clan members donations/receives")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def donations(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        async def default(clan):
            data = ""
            async for player in clan.get_detailed_members():
                data += f"{player.donations:<7}{player.received:<7}{player.name:<16}\n"

            embed = discord.Embed(colour=clan_embed_colour(clan.level))
            embed.description = f"```Don.   Rec.   Name\n{data}```"
            embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            return embed

        async def donations_sorter(clan, reverse=False):
            data = ""
            total_donations = 0
            total_receives = 0
            for player in sorted(
                await clan.get_detailed_members().flatten(), key=lambda p: p.donations, reverse=reverse
            ):
                total_donations += player.donations
                total_receives += player.received
                data += f"{player.donations:<7}{player.received:<7}{player.name}\n"

            embed = discord.Embed(colour=clan_embed_colour(clan.level))
            embed.description = f"```Don.   Rec.   Name\n{data}```"
            embed.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
            embed.set_footer(text=f"Total Donations: {total_donations} | Total Receives: {total_receives}")
            return embed

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await DonationView.send_message(
                interaction, await default(clan), await donations_sorter(clan), await donations_sorter(clan, True)
            )

    @app_commands.command(description="Tells you about the heroes level of clan members")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def heroes(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        async def heroes_data(clan):
            colour = clan_embed_colour(clan.level)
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
                    f"{player.name:<17}`\n"  # type: ignore
                )
                return e

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await interaction.edit_original_message(embed=await heroes_data(clan))

    @app_commands.command(description="Tells you about the clan members current trophies with attack/defence wins")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def trophies(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        async def trophies_data(clan):
            data = ""
            colour = clan_embed_colour(clan.level)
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
            embed.set_footer(icon_url=self.bot.user.display_avatar.url, text=f"Total Members - {clan.member_count}")  # type: ignore
            return embed

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await interaction.edit_original_message(embed=await trophies_data(clan))

    @app_commands.command(description="Gives the clan badge in the high quality image format")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def badge(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        def badge_image(clan):
            embed = discord.Embed(title=f"{clan.name} - {clan.tag}")
            if clan.badge:
                embed.set_image(url=clan.badge.url)
            return embed

        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            await interaction.edit_original_message(embed=badge_image(clan))

    @app_commands.command(name="supertroops", description="Tells you about the active super troops of clan members")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(member="Discord Member")
    async def super_troops(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_command_args(interaction, position, tag, member)
        if clan_tag:
            clan = await self.get_clan(interaction, clan_tag)
            data = await super_troops_board(clan)
            await interaction.edit_original_message(embed=data)

    @app_commands.command(
        name="summarydonations", description="Gives the top 10 donator/receiver for all the clans linked"
    )
    async def summary_donations(self, interaction: discord.Interaction):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        query = """SELECT clan_tag FROM clan_ver_conf WHERE guild_id = $1"""
        fetch = await self.bot.db.fetch(query, interaction.guild_id)
        if not fetch:
            raise commands.BadArgument("No clan is linked to this server. Please run any setup command to link first.")

        total_data = []
        clans = []
        async for clan in self.bot.coc.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            if clan.member_count == 0:
                continue
            clans.append(clan.name)
            async for player in clan.get_detailed_members():  # type: ignore
                query = """SELECT player_tag, SUM(donations) AS "don", SUM(receives) AS "rec" FROM donation_records
                           WHERE clan_tag = $1 GROUP BY player_tag"""
                fetch = await self.bot.db.fetch(query, clan.tag)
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
            data = "".join(
                f"{emojis.green_numbers[idx + 1]} `{details[0]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n"
                for idx, details in enumerate(top_donor)
            )

            embed.add_field(name="Top 10 Donations", value=data, inline=False)
        if top_receivers:
            data = "".join(
                f"{emojis.orange_numbers[idx + 1]} `{details[1]:<6}` `{details[2]:<15}` `{details[3]:<15}`\n"
                for idx, details in enumerate(top_receivers)
            )

            embed.add_field(name="Top 10 Receives", value=data, inline=False)
        await interaction.edit_original_message(embed=embed)
        total_data.clear()


async def setup(bot: ClashFreak) -> None:
    await bot.add_cog(ClanAppCommands(bot))
