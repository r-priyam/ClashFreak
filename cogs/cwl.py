from __future__ import annotations

import random
from datetime import datetime
from typing import Optional, Tuple

import discord
import inflect
from discord.ext import commands
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from cogs.utils import emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.converters import UserClanWarLeagueConverter, UserClanWarLeagueGroupConverter
from cogs.utils.emojis import town_hall_emojis
from cogs.utils.helper_classes import ClanWarLeagueHelper
from cogs.utils.time_danny import human_timedelta


class CwlView(discord.ui.View):
    def __init__(self, ctx, **kwargs) -> None:
        super().__init__(timeout=300)
        self.ctx: commands.Context = ctx
        embed = kwargs["embeds"].get
        status = kwargs["status"].get

        self.message: Optional[discord.Message] = None
        self.one: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_one"), status("round_one"))
        self.two: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_two"), status("round_two"))
        self.three: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_three"), status("round_three"))
        self.four: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_four"), status("round_four"))
        self.five: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_five"), status("round_five"))
        self.six: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_six"), status("round_six"))
        self.seven: Tuple[Optional[discord.Embed], Optional[str]] = (embed("round_seven"), status("round_seven"))

    def _button_colour(self, state) -> discord.ButtonStyle:
        colour = {
            "winning": discord.ButtonStyle.green,
            "losing": discord.ButtonStyle.red,
            "tied": discord.ButtonStyle.blurple,
            "won": discord.ButtonStyle.green,
            "lost": discord.ButtonStyle.red,
            "tie": discord.ButtonStyle.blurple,
            "preparation": discord.ButtonStyle.gray,
        }
        return colour.get(state) or discord.ButtonStyle.gray

    def _button_emoji(self, state) -> discord.PartialEmoji:
        emoji = {
            "winning": discord.PartialEmoji(name="war", id=882715448188227635),
            "losing": discord.PartialEmoji(name="war", id=882715448188227635),
            "tied": discord.PartialEmoji(name="war", id=882715448188227635),
            "won": discord.PartialEmoji(name="win", id=882701330035114067),
            "lost": discord.PartialEmoji(name="lost", id=882701258635509851),
            "tie": discord.PartialEmoji(name="draw", id=882860602186412033),
            "preparation": discord.PartialEmoji(name="prep", animated=True, id=882849225602392074),
        }
        return emoji.get(state) or discord.PartialEmoji(name="timer", animated=True, id=882710793878126612)

    def _button_label(self, state) -> str:
        label = {"winning": "B", "losing": "B", "tied": "B", "won": "W", "lost": "L", "tie": "T", "preparation": "P"}
        return label.get(state) or "N"

    def button_label(self) -> None:
        self._round_one.label = f"Round 1 \u2009\u2009({self._button_label(self.one[1])})"
        self._round_two.label = f"Round 2 \u2009({self._button_label(self.two[1])})"
        self._round_three.label = f"Round 3 ({self._button_label(self.three[1])})"
        self._round_four.label = f"Round 4 ({self._button_label(self.four[1])})"
        self._round_five.label = f"Round 5 ({self._button_label(self.five[1])})"
        self._round_six.label = f"Round 6 ({self._button_label(self.six[1])})"
        self._round_seven.label = f"Round 7 ({self._button_label(self.seven[1])})"

    def disable_button(self) -> None:
        self._round_two.disabled = not self.two[0]
        self._round_three.disabled = not self.three[0]
        self._round_four.disabled = not self.four[0]
        self._round_five.disabled = not self.five[0]
        self._round_six.disabled = not self.six[0]
        self._round_seven.disabled = not self.seven[0]

    def button_colour(self) -> None:
        self._round_one.style = self._button_colour(self.one[1])
        self._round_two.style = self._button_colour(self.two[1])
        self._round_three.style = self._button_colour(self.three[1])
        self._round_four.style = self._button_colour(self.four[1])
        self._round_five.style = self._button_colour(self.five[1])
        self._round_six.style = self._button_colour(self.six[1])
        self._round_seven.style = self._button_colour(self.seven[1])

    def button_emoji(self) -> None:
        self._round_one.emoji = self._button_emoji(self.one[1])
        self._round_two.emoji = self._button_emoji(self.two[1])
        self._round_three.emoji = self._button_emoji(self.three[1])
        self._round_four.emoji = self._button_emoji(self.four[1])
        self._round_five.emoji = self._button_emoji(self.five[1])
        self._round_six.emoji = self._button_emoji(self.six[1])
        self._round_seven.emoji = self._button_emoji(self.seven[1])

    async def on_timeout(self) -> None:
        if self.message:
            await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id in (*self.ctx.bot.owner_ids, self.ctx.author.id):
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Round 1 - P", style=discord.ButtonStyle.gray, row=1)
    async def _round_one(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.one[0])

    @discord.ui.button(label="Round 2 - N", style=discord.ButtonStyle.gray, row=1)
    async def _round_two(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.two[0])

    @discord.ui.button(label="Round 3", style=discord.ButtonStyle.gray, row=2)
    async def _round_three(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.three[0])

    @discord.ui.button(label="Round 4", style=discord.ButtonStyle.gray, row=2)
    async def _round_four(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.four[0])

    @discord.ui.button(label="Round 5", style=discord.ButtonStyle.gray, row=3)
    async def _round_five(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.five[0])

    @discord.ui.button(label="Round 6 (N)", style=discord.ButtonStyle.gray, row=3)
    async def _round_six(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.six[0])

    @discord.ui.button(label="Round 7", style=discord.ButtonStyle.gray, row=4)
    async def _round_seven(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.seven[0])

    @discord.ui.button(
        label="Confused\u2800\u2009\u2009\u2009\u2009",
        style=discord.ButtonStyle.gray,
        row=4,
        emoji="\N{WHITE QUESTION MARK ORNAMENT}",
    )
    async def info(self, _, interaction: discord.Interaction) -> None:
        button = """**Buttons Explanation**

                    `Disabled Button` and <a:timer:882710793878126612>: No round data available.

                    **Enabled Buttons**

                    <a:prep:882849225602392074> and Grey colour: Preparation day.
                    <a:war:882715448188227635> and Green colour: Battle day and winning war.
                    <a:war:882715448188227635> and Blurple colour: Battle day and War tied.
                    <a:war:882715448188227635> and Red colour: Battle day and losing war.
                    <:win:882701330035114067> and Green colour: War won.
                    <:lost:882701258635509851> and Red colour: War lost.
                    <:draw:882860602186412033> and Blurple colour: War tie.

                    **Abbreviations**

                    `P`: Preparation day.
                    `B`: Battle day.
                    `W`: War won.
                    `L`: War lost.
                    `T`: War tie.
                    `N`: Round data not available.
                """
        button_help = "".join(f"{line.strip()}\n" for line in button.splitlines())
        embed = discord.Embed(title="Rounds Pagination Information", description=button_help)
        await interaction.response.edit_message(embed=embed)

    @classmethod
    async def send_message(cls, ctx, msg, default, **kwargs):
        self = cls(ctx, **kwargs)
        self.button_label()
        self.disable_button()
        self.button_colour()
        self.button_emoji()
        self.message = await msg.edit(embed=default, view=self)
        return self


class ClanWarLeague(commands.Cog, name="Cwl"):
    """Clan War League relaeted commands.

    **`{prefix}cwl attacks`**
    Tells you about the attacks by a clan in all the rounds

    **`{prefix}cwl export`**
    Export all the players performance in the Excel spreadsheet for the clan in league

    **`{prefix}cwl players`**
    Tells you about the players selected for all the available rounds of clan and opponent

    **`{prefix}cwl ranks`**
    Get all the clans rank in the current league group

    **`{prefix}cwl roster`**
    Tells you the roster(composition) of all the clans in league group

    **`{prefix}cwl rounds`**
    Tells you about all the available wars in the league

    **`{prefix}cwl squad`**
    Tells you the master roster of players in the current league

    **`{prefix}cwl stars`**
    Get a list of total stars by clan member in the current league

    **`{prefix}cwl war`**
    Tells you about the current league war with some basic stats and clan rosters
    """

    def __init__(self, bot):
        self.bot = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="champion1", id=790904988574285854)

    @commands.group()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def cwl(self, ctx):
        """All commands related to clan war league"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("Cwl")

    @cwl.command()
    async def squad(self, ctx, *args):
        """Tells you the master roster of players in the current league.
        These players were selected while searching for the league war.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl squad`
        <:02:813801187992141824>`{prefix}cwl squad #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl squad Nick_`
        <:04:813801188809375764>`{prefix}cwl squad @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl squad 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
        message = await ctx.send(embed=embed)

        embed = discord.Embed(description="<:join:787300698030342185> `In Game Name     Tag        `\n")
        for clan in war.league_group.clans:
            if clan.tag == war.clan.tag:
                embed.colour = await clan_embed_colour(clan.level)
                embed.set_author(name=f"{clan.name} ({clan.tag})", url=clan.share_link, icon_url=clan.badge.url)
                embed.set_footer(text=f"War Against: {war.opponent.name}", icon_url=self.bot.user.display_avatar.url)
                for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                    embed.description += f"{town_hall_emojis[x.town_hall]:<3} `{x.name:<16} {x.tag:<11}`\n"
        await message.edit(embed=embed)

    @staticmethod
    async def cwl_war(war, data) -> discord.Embed:
        if war.state == "preparation":
            e = discord.Embed(colour=data.embed_colour)
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(
                name="Preparation Day Against",
                value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})",
            )
            time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
            e.add_field(
                name="War State",
                value=f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: Ends in {time}",
                inline=False,
            )
            e.add_field(name=f"Clan Rosters\n{war.clan.name}", value=f"\u200b{data.clan_composition}", inline=False)
            e.add_field(name=war.opponent.name, value=f"\u200b{data.opponent_composition}", inline=False)
            e.set_footer(text=f"Round #{await data.round_number}")
            return e

        clan_destruction = f"{war.clan.destruction:.2f}"
        opponent_destruction = f"{war.opponent.destruction:.2f}"
        time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'

        e = discord.Embed(colour=data.embed_colour)
        e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)

        war_details = (
            f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n"
            f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: {time}"
        )
        e.add_field(
            name="War Against" if war.state == "inWar" else "War Ended Against", value=war_details, inline=False
        )
        war_stats = (
            f"`{war.clan.stars:>6}` <:star:854759881893740555> `{war.opponent.stars:<6}`\n"
            f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
            f"`{clan_destruction:>6}` <:destruction:782919990356606976> `{opponent_destruction:<6}`"
        )
        e.add_field(name="War Stats", value=war_stats, inline=False)
        e.add_field(name=f"Clan Rosters\n{war.clan.name}", value=f"\u200b{data.clan_composition}", inline=False)
        e.add_field(name=war.opponent.name, value=f"\u200b{data.opponent_composition}", inline=False)
        e.set_footer(text=await data.footer_text)
        return e

    @cwl.command()
    async def war(self, ctx, *args):
        """Tells you about the current league war with some basic stats and clan rosters.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl war`
        <:02:813801187992141824>`{prefix}cwl war #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl war Nick_`
        <:04:813801188809375764>`{prefix}cwl war @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl war 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
        message = await ctx.send(embed=embed)
        war_data = await self.cwl_war(war, ClanWarLeagueHelper.cwl_data(ctx, war))
        await message.edit(embed=war_data)

    @staticmethod
    async def cwl_attacks(ctx, war, war_tags) -> discord.Embed:
        data = ClanWarLeagueHelper.cwl_data(ctx, war, war_tags)
        if war.state == "preparation":
            e = discord.Embed(colour=data.embed_colour)
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(
                name="Preparation Day Against",
                value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})",
            )
            time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
            e.add_field(
                name="War State",
                value=f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: Ends in {time}",
                inline=False,
            )
            e.set_footer(text=await data.footer_text)
            return e

        time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'
        stars = {3: "⭐⭐⭐", 2: "⭐⭐", 1: "⭐", 0: "🔴"}
        attackers_tag = [tag.attacker_tag for tag in war.clan.attacks]
        attacks_remaining = "".join(
            f"{attacker.map_position:<3}{attacker.town_hall:<3}{attacker.name:<16}\n"
            for attacker in sorted(war.clan.members, key=lambda b: b.map_position, reverse=False)
            if attacker.tag not in attackers_tag
        )

        attacks_done = "".join(
            f"{attacker.attacker.map_position:<3}{attacker.attacker.town_hall:<3}"
            f"{attacker.attacker.name:<16}{attacker.destruction:<4}{stars[attacker.stars]}\n"
            for attacker in sorted(
                war.clan.attacks,
                key=lambda b: b.attacker.map_position,
                reverse=False,
            )
        )

        attacks_remaining_text = "Attack Remaining" if war.state == "inWar" else "Attack Missed"
        e = discord.Embed(colour=data.embed_colour)
        e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)
        war_details = (
            f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n"
            f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: {time}"
        )
        e.add_field(
            name="War Against" if war.state == "inWar" else "War Ended Against", value=war_details, inline=False
        )
        e.set_footer(text=await data.footer_text)
        if len(attacks_remaining) == 0:
            e.add_field(
                name="<:green:770283297422835722>Attack Completed",
                value=f"```#  TH In Game Name   %age Stars\n{attacks_done}```",
                inline=False,
            )
        elif len(attacks_done) == 0:
            e.add_field(
                name=f"<:red:770283275246632981> {attacks_remaining_text}",
                value=f"```#  TH  In Game Name\n{attacks_remaining}```",
                inline=False,
            )
        else:
            e.add_field(
                name="<:green:770283297422835722>Attack Completed",
                value=f"```#  TH In Game Name   %age Stars\n{attacks_done}```",
                inline=False,
            )
            e.add_field(
                name=f"<:red:770283275246632981> {attacks_remaining_text}",
                value=f"```#  TH  In Game Name\n{attacks_remaining}```",
                inline=False,
            )
        return e

    @cwl.command()
    async def attacks(self, ctx, *args):
        """Tells you about the attacks by a clan in all the rounds.
        This fetches all the available rounds so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl attacks`
        <:02:813801187992141824>`{prefix}cwl attacks #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl attacks Nick_`
        <:04:813801188809375764>`{prefix}cwl attacks @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl attacks 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        data = ClanWarLeagueHelper.cwl_data(ctx, war)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        p = inflect.engine()
        embeds = {}
        status = {}
        last_war = False
        wars = 0
        for _league_war in await data.league_wars:
            wars += 1
            attack = await self.cwl_attacks(ctx, _league_war, data.war_tags)
            embeds[f"round_{p.number_to_words(wars)}"] = attack
            status[f"round_{p.number_to_words(wars)}"] = _league_war.status or "preparation"
            if wars == 6 and _league_war.state != "warEnded":
                last_war = True

        round_number = p.number_to_words(len(embeds) - 1 if not last_war else len(embeds) + 1)
        kwargs = {"embeds": embeds, "status": status}
        await CwlView.send_message(ctx, msg, embeds.get(f"round_{round_number}"), **kwargs)

    async def cwl_total_stars(self, ctx, group, clan):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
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

            count = 0
            for member in war.clan.members:
                try:
                    players_att[member.tag] += count + 1
                except KeyError:
                    players_att[member.tag] = count + 1

        final_data = []
        for player_tag, stars_count in players.items():
            player = await self.bot.coc.get_player(player_tag)
            final_data.append(
                (
                    emojis.town_hall_emojis[player.town_hall],
                    stars_count,
                    players_dest.get(player_tag, 0),
                    players_star.get(player_tag, 0),
                    players_att.get(player_tag, 0),
                    player.name,
                )
            )

        final_data.sort(key=lambda star: (star[1], star[2]), reverse=True)
        player_stats = "".join(
            f"{player_data[0]}`{index + 1:<3}{player_data[1]:<5}{player_data[2]:<4}{player_data[3]}/"
            f"{player_data[4]:<3}{player_data[5]:<16}`\n"
            for index, (player_data) in enumerate(final_data)
        )

        if not player_stats:
            e = discord.Embed(description="No one attacked yet")
        else:
            e = discord.Embed(
                description=f"**CWL Players Leaderboard**\n<:h:862269426354749511>`#  Stars  % Att.     "
                f"IGN         `\n{player_stats}",
                colour=0x1F8B4C,
            )
        e.set_author(name=f"{clan.name} {clan.tag}", icon_url=clan.badge.url)
        await message.edit(embed=e)

    @cwl.command()
    async def stars(self, ctx, *args):
        """Get a list of total stars by clan member in the current league.
        This fetches all the league rounds so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl stars`
        <:02:813801187992141824>`{prefix}cwl stars #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl stars Nick_`
        <:04:813801188809375764>`{prefix}cwl stars @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl stars 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        group, clan = await UserClanWarLeagueGroupConverter().convert(ctx, *args)
        await self.cwl_total_stars(ctx, group, clan)

    @staticmethod
    async def cwl_clans_ranking(ctx, group):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
        message = await ctx.send(embed=embed)
        import math

        total_destruction = {}
        clan_stars = {}
        final_data = []
        clan_tags = [clan.tag for clan in group.clans]
        for clan_tag in clan_tags:
            async for war in group.get_wars_for_clan(clan_tag):
                bonus_stars = 10 if war.status == "won" else 0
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
        data_to_send = "".join(
            f"{index + 1}. {data[2]:<4} {data[3]:<6} {data[1]:<10} {data[0]}\n" for index, data in enumerate(final_data)
        )

        embed = discord.Embed(
            title=f'{datetime.now().strftime("%B")} CWL Clan Rankings',
            description=f"```#  🌟    🔥    Clan Tag   Clan Name\n{data_to_send}```",
            color=ctx.green,
            timestamp=discord.utils.utcnow(),
        )
        await message.edit(embed=embed)

    @cwl.command()
    async def ranks(self, ctx, *args):
        """Get all the clans rank in the current league group.
        This fetches all the league wars so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl ranks`
        <:02:813801187992141824>`{prefix}cwl ranks #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl ranks Nick_`
        <:04:813801188809375764>`{prefix}cwl ranks @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl ranks 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        group, clan = await UserClanWarLeagueGroupConverter().convert(ctx, *args)
        await self.cwl_clans_ranking(ctx, group)

    @staticmethod
    def composition_helper(clan):
        clan_detail_one = {}
        for member in sorted(clan.members, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in clan_detail_one:
                clan_detail_one[member.town_hall] = 0
            clan_detail_one[member.town_hall] += 1
        composition_format = ""
        line_break = 0
        for town_hall, count in clan_detail_one.items():
            line_break += 1
            composition_format += f"{town_hall_emojis[town_hall]} `{count}`"
            if line_break == 5:
                line_break = 0
                composition_format += "\n"
        return composition_format

    @cwl.command()
    async def roster(self, ctx, *args):
        """Tells you the roster(composition) of all the clans in league group.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl roster`
        <:02:813801187992141824>`{prefix}cwl roster #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl roster Nick_`
        <:04:813801188809375764>`{prefix}cwl roster @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl roster 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xFF3333)
        msg = await ctx.send(embed=embed)
        data = ClanWarLeagueHelper.cwl_data(ctx, war)
        fields = []
        e = discord.Embed(title=f'{datetime.now().strftime("%B")} Season CWL Roster')
        for clan_position, clan in enumerate(war.league_group.clans, start=1):
            data = self.composition_helper(clan)
            fields.append((f"{clan_position}. {clan.name} ({clan.tag})", data, False))
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
        await msg.edit(embed=e)

    @staticmethod
    async def war_players(war, data):
        e = discord.Embed(colour=data.embed_colour)
        e.add_field(
            name=f"{war.clan.name} players", value=f"```#  TH In Game Name\n{data.home_players}```", inline=False
        )
        e.add_field(
            name=f"{war.opponent.name} players",
            value=f"```#  TH In Game Name\n{data.opponent_players}```",
            inline=False,
        )
        e.set_author(name=war.clan.name, icon_url=war.clan.badge.url)
        e.set_footer(text=await data.footer_text)
        return e

    @cwl.command()
    async def players(self, ctx, *args):
        """Tells you about the players selected for all the available rounds of clan and opponent.
        This fetches all the league rounds so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl players`
        <:02:813801187992141824>`{prefix}cwl players #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl players Nick_`
        <:04:813801188809375764>`{prefix}cwl players @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl players 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        data = ClanWarLeagueHelper.cwl_data(ctx, war)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        p = inflect.engine()
        embeds = {}
        status = {}
        last_war = False
        wars = 0
        for _league_war in await data.league_wars:
            wars += 1
            data_for_war = ClanWarLeagueHelper.cwl_data(ctx, _league_war, data.war_tags)
            members_details = await self.war_players(_league_war, data_for_war)
            embeds[f"round_{p.number_to_words(wars)}"] = members_details
            status[f"round_{p.number_to_words(wars)}"] = _league_war.status or "preparation"
            if wars == 6 and _league_war.state != "warEnded":
                last_war = True

        round_number = p.number_to_words(len(embeds) - 1 if not last_war else len(embeds) + 1)
        kwargs = {"embeds": embeds, "status": status}
        await CwlView.send_message(ctx, msg, embeds.get(f"round_{round_number}"), **kwargs)

    @cwl.command()
    async def rounds(self, ctx, *args):
        """Tells you about all the available wars in the league.
        This fetches all the league wars for a clan so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl rounds`
        <:02:813801187992141824>`{prefix}cwl rounds #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl rounds Nick_`
        <:04:813801188809375764>`{prefix}cwl rounds @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl rounds 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserClanWarLeagueConverter().convert(ctx, *args)
        data = ClanWarLeagueHelper.cwl_data(ctx, war)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        p = inflect.engine()
        embeds = {}
        status = {}
        last_war = False
        wars = 0
        for _league_war in await data.league_wars:
            wars += 1
            data_for_war = ClanWarLeagueHelper.cwl_data(ctx, _league_war, data.war_tags)
            round_details = await self.cwl_war(_league_war, data_for_war)
            embeds[f"round_{p.number_to_words(wars)}"] = round_details
            status[f"round_{p.number_to_words(wars)}"] = _league_war.status or "preparation"
            if wars == 6 and _league_war.state != "warEnded":
                last_war = True

        round_number = p.number_to_words(len(embeds) - 1 if not last_war else len(embeds) + 1)
        kwargs = {"embeds": embeds, "status": status}
        await CwlView.send_message(ctx, msg, embeds.get(f"round_{round_number}"), **kwargs)

    @cwl.command()
    @commands.cooldown(3, 300, commands.BucketType.user)
    async def export(self, ctx, *args):
        """Export all the players performance in the Excel spreadsheet for the clan in league.
        This fetches all the league wars and then writes it in excel sheet so it's a bit slow process.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}cwl export`
        <:02:813801187992141824>`{prefix}cwl export #2RUYVJVU`
        <:03:813801187882172466>`{prefix}cwl export Nick_`
        <:04:813801188809375764>`{prefix}cwl export @Nick_#8044`
        <:05:813801189417156638>`{prefix}cwl export 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        group, default_clan = await UserClanWarLeagueGroupConverter().convert(ctx, *args)
        message = await ctx.send(
            embed=discord.Embed(description="Generating Excel Data <a:loading:784651381419409408>")
        )
        data = {}
        opponent_tags = []
        stars = {}
        total_destruction = {}
        defense_percentage = {}
        defence_take = {}
        player_attacks = {}
        (
            war_attacks_one,
            war_attacks_two,
            war_attacks_three,
            war_attacks_four,
            war_attacks_five,
            war_attacks_six,
            war_attacks_seven,
        ) = ({}, {}, {}, {}, {}, {}, {})
        helper = {
            1: war_attacks_one,
            2: war_attacks_two,
            3: war_attacks_three,
            4: war_attacks_four,
            5: war_attacks_five,
            6: war_attacks_six,
            7: war_attacks_seven,
        }

        for clan in group.clans:
            if clan.tag == default_clan.tag:
                for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                    data[x.tag] = {"name": x.name, "town_hall": x.town_hall}

        async for war in group.get_wars_for_clan(default_clan.tag):
            opponent_tags.append(war.opponent.tag)

        async for war in group.get_wars_for_clan(default_clan.tag):
            for i in range(len(group.rounds)):
                for member in war.clan.members:
                    if war.opponent.tag == opponent_tags[i]:
                        war_attacks = helper[i + 1]
                        war_attacks[member.tag] = war_attacks.get(member.tag, 0) + member.star_count

        async for war in group.get_wars_for_clan(default_clan.tag):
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

            count = 0
            for member in war.clan.members:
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

        final_data = [
            [
                y["name"],
                x,
                y["town_hall"],
                *[helper[i].get(x, "x") for i in helper],
                stars.get(x, 0),
                total_destruction.get(x, 0),
                player_attacks.get(x, "x"),
                defence_take.get(x, "x"),
                defense_percentage.get(x, "x"),
            ]
            for x, y in data.items()
        ]

        final_data.sort(key=lambda star: (star[10], star[11]), reverse=True)

        final_data.insert(
            0,
            [
                "Player Name",
                "Player Tag",
                "Town Hall",
                "War 1 Star(s)",
                "War 2 Star(s)",
                "War 3 Star(s)",
                "War 4 Star(s)",
                "War 5 Star(s)",
                "War 6 Star(s)",
                "War 7 Star(s)",
                "Total Stars",
                "Total Destruction",
                "Rounds Played",
                "Defence Take",
                "Total Defence",
            ],
        )
        wb = Workbook()
        ws = wb.active

        for row_data in final_data:
            ws.append(row_data)

        cells = ["A1", "B1", "C1", "D1", "E1", "F1", "G1", "H1", "I1", "J1", "K1", "L1", "M1", "N1", "O1"]
        for cell in cells:
            ws[cell].font = Font(bold=True)

        columns = [
            ("A", 19),
            ("B", 17),
            ("C", 10),
            ("D", 13),
            ("E", 13),
            ("F", 13),
            ("G", 13),
            ("H", 13),
            ("I", 13),
            ("J", 13),
            ("K", 11),
            ("L", 17),
            ("M", 15),
            ("N", 14),
            ("O", 14),
        ]
        for column_name, column_width in columns:
            ws.column_dimensions[column_name].width = column_width

        for row in ws[1: ws.max_row]:
            for cell_number in range(15):
                cell = row[cell_number]
                cell.alignment = Alignment(horizontal="center")

        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"), top=Side(style="thin"), bottom=Side(style="thin")
        )

        colours = random.choice(["CD6155", "EC7063", "AF7AC5", "5DADE2", "48C9B0", "EB984E"])
        for row_count, rows in enumerate(
            ws.iter_rows(min_row=1, max_row=len(data) + 1, min_col=1, max_col=15), start=1
        ):
            for cell in rows:
                if row_count % 2 != 0:
                    cell.fill = PatternFill(start_color=colours, end_color=colours, fill_type="lightDown")
                else:
                    cell.fill = PatternFill(start_color="ffffff", end_color="ffffff", fill_type="solid")
                cell.border = thin_border
        ws.insert_rows(1, amount=2)
        ws.merge_cells(start_row=1, start_column=1, end_row=2, end_column=15)
        ws["A1"].value = f'{default_clan.name} {datetime.now().strftime("%B %Y")} CWL Export'
        ws["A1"].font = Font(size=25, bold=True, underline="single", color=colours)
        ws["A1"].alignment = Alignment(horizontal="center")

        wb.save(f"data/cwl_excel_files/{default_clan.name}.xlsx")
        await ctx.send(file=discord.File(f"data/cwl_excel_files/{default_clan.name}.xlsx"))
        embed = discord.Embed()
        embed.title = default_clan.name
        embed.url = default_clan.share_link
        embed.description = f"{emojis.cwl_badge[default_clan.war_league.name]} {default_clan.war_league.name}"
        embed.set_thumbnail(url=default_clan.badge.url)
        await message.edit(embed=embed)

    @cwl.before_invoke
    async def before_activity(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return


def setup(bot):
    bot.add_cog(ClanWarLeague(bot))
