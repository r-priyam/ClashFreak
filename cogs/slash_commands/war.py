from __future__ import annotations

import contextlib
import itertools
import math
import random
from typing import Optional

import coc
import discord
from discord import app_commands
from discord.ext import commands
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import format_relative, human_timedelta
from cogs.utils.war_events_helper import war_attacks, war_message
from core import ClashFreak, Cog

status_message = {
    "winning": "You are winning the war",
    "won": "You won the war",
    "tied": "War tied",
    "tie": "War tied",
    "losing": "you are losing the war",
    "lost": "You lost the war",
}


class WarButton(discord.ui.Button):
    def __init__(self, label, style):
        super().__init__(label=label, style=style, row=0)

    async def get_missed(self):
        assert self.view is not None
        query = """SELECT player_tag, attacks_missed FROM war_missed_attacks WHERE war_id = $1"""
        fetch = await self.view.ctx.db.fetch(query, self.view.war_id)
        embed = discord.Embed()
        embed.color = self.view.ctx.red
        if not fetch:
            embed.description = "No attack missed"
            return embed

        missed = {n["player_tag"]: n["attacks_missed"] for n in fetch}
        names = {}
        async for player in self.view.ctx.coc.get_players(missed.keys()):
            names[player.tag] = player.name

        data = "".join(f"  {attacks}      {names.get(player_tag)}\n" for player_tag, attacks in missed.items())
        embed.description = f"```\nMissed   In game name\n{data}```"
        return embed

    async def get_attacks(self):
        assert self.view is not None
        query = """SELECT SUM(stars), player_tag FROM war_attacks where war_id = $1 GROUP BY player_tag ORDER BY
                   player_tag
                """
        fetch = await self.view.ctx.db.fetch(query, self.view.war_id)
        names = {}
        attacks = {n["player_tag"]: n["sum"] for n in fetch}
        async for player in self.view.ctx.coc.get_players(attacks.keys()):
            names[player.tag] = player.name

        embed = discord.Embed()
        embed.color = self.view.ctx.green
        data = "".join(f"  {attacks}     {names.get(player_tag)}\n" for player_tag, attacks in attacks.items())
        embed.description = f"```\nStars   In game name\n{data}```"
        return embed

    async def callback(self, interaction: discord.Interaction):
        assert self.view is not None
        for item in self.view.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = False
        self.disabled = True
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=self.view.ctx.green)
        await interaction.response.edit_message(embed=embed)

        if self.label == "Missed Attacks":
            await interaction.edit_original_message(embed=await self.get_missed(), view=self.view)
        else:
            await interaction.edit_original_message(embed=await self.get_attacks(), view=self.view)


class WarSelect(discord.ui.Select["WarView"]):
    def __init__(self, war_data) -> None:
        super().__init__(placeholder="Select War..", row=1)
        self.buttons_added = False
        self.war_data = war_data
        self.__fill_options()

    def __fill_options(self) -> None:
        self.war_data.pop(0)
        for data in self.war_data:
            self.add_option(label=f"War against: {data[1]}", value=str(data[0]))

    def add_button(self):
        assert self.view is not None
        buttons = [("Attacks", discord.ButtonStyle.green), ("Missed Attacks", discord.ButtonStyle.red)]
        for button in buttons:
            self.view.add_item(WarButton(button[0], button[1]))
        self.buttons_added = True

    def handle_select(self):
        assert self.view is not None
        if int(self.values[0]) != self.view.war_id:
            for item in self.view.children:
                if isinstance(item, discord.ui.Button):
                    item.disabled = False

    async def war_message(self):
        assert self.view is not None
        query = """SELECT opponent_name, end_time FROM war_records WHERE war_id = $1"""
        fetch = await self.view.interaction.client.db.fetchrow(query, self.view.war_id)  # type: ignore
        embed = discord.Embed(colour=discord.Colour.light_gray())
        embed.add_field(
            name="War Ended Against",
            value=f"Opponent Name: {fetch['opponent_name']}\nEnded: {format_relative(fetch['end_time'])}",
        )
        return embed

    async def callback(self, interaction: discord.Interaction):
        assert self.view is not None
        if not self.buttons_added:
            self.add_button()

        self.handle_select()
        self.view.war_id = int(self.values[0])
        await interaction.response.edit_message(embed=await self.war_message(), view=self.view)


class WarView(discord.ui.View):
    def __init__(self, interaction, clan_tag, war_data):
        super().__init__(timeout=300)
        self.add_item(WarSelect(war_data))
        self.clan_tag = clan_tag
        self.interaction: discord.Interaction = interaction
        self.war_id: Optional[int] = None

    async def on_timeout(self) -> None:
        with contextlib.suppress(discord.HTTPException):
            await self.interaction.edit_original_message(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.interaction.user.id:
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @classmethod
    async def start(cls, interaction: discord.Interaction, clan_tag, embed):
        query = """SELECT opponent_name, war_id FROM war_records WHERE clan_tag = $1 ORDER BY end_time DESC LIMIT 11"""
        fetch = await interaction.client.db.fetch(query, clan_tag)  # type: ignore
        if not fetch or len(fetch) <= 1:
            raise commands.BadArgument(
                "You must have the war feed enabled to run this command and bot should have tracked at least one war."
            )
        self = cls(interaction, clan_tag, [(n["war_id"], n["opponent_name"]) for n in fetch])
        await interaction.edit_original_message(embed=embed, view=self)
        return self


class WarAppCommands(Cog):
    @app_commands.command(description='Get the clan current war information with some basic stats')
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(member="Discord Member")
    async def war(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_clan_tag(interaction, tag, position, member)
        war = await self.get_war(clan_tag)
        await interaction.edit_original_message(embed=await war_message(war))

    @staticmethod
    async def remaining_attack(interaction: discord.Interaction, war: coc.wars.ClanWar) -> None:
        assert war and war.clan and war.opponent and war.clan.badge and war.opponent.badge
        if war.state == "preparation":
            embed = discord.Embed(description=f"Clan is currently in Preparation day against {war.opponent.name}")
            embed.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            await interaction.edit_original_message(embed=embed)
            return

        text = 'Remaining' if war.state != 'warEnded' else 'Missed'
        one, two = war_attacks(war)
        if len(one) > 0:
            embed = discord.Embed(
                title=war.clan.name,
                url=war.clan.share_link,
                description=f"War against: {war.opponent.name}\n\n**One Attack {text}:**\n{one}",
                colour=clan_embed_colour(war.clan.level),
            ).set_thumbnail(url=war.clan.badge.small)
            await interaction.edit_original_message(embed=embed)

        if len(two) > 0:
            embed = discord.Embed(
                title=war.clan.name,
                url=war.clan.share_link,
                description=f"War against: {war.opponent.name}\n\n**Two Attacks {text}:**\n{two}",
                colour=clan_embed_colour(war.clan.level),
            ).set_thumbnail(url=war.clan.badge.small)
            if len(one) > 0:
                await interaction.followup.send(embed=embed)
            else:
                await interaction.edit_original_message(embed=embed)

    @app_commands.command(description='Get the list of remaining attack(s) for current war of a clan')
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(member="Discord Member")
    async def remaining(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_clan_tag(interaction, tag, position, member)
        war = await self.get_war(clan_tag)
        await self.remaining_attack(interaction, war)

    @staticmethod
    async def war_attack_say(interaction: discord.Interaction, war):
        attacks = {}
        data = [(a.attacker.name, a.attacker_tag, a.stars, a.destruction) for a in war.clan.attacks]

        for n, t, s, p in data:
            if t in attacks:
                attack_one = attacks.get(t)
                if attack_one and attack_one["first_attack"] and attack_one["first_destruction"] is not None:
                    attacks[t] = {
                        "name": n,
                        "first_attack": s,
                        "first_destruction": f"{p}%",
                        "second_attack": attack_one["first_attack"],
                        "second_destruction": f'{attack_one["first_destruction"]}',
                    }
            else:
                attacks[t] = {
                    "name": n,
                    "first_attack": s,
                    "first_destruction": f"{p}%",
                    "second_attack": None,
                    "second_destruction": None,
                }

        max_lines, war_data = 26, []
        lines = "**` # `**  **`Attack 1   Attack 2 `** **`     IGN       `**\n"
        for member in war.clan.members:
            values = attacks.get(member.tag)
            if values and values["first_attack"] is not None:
                _attack_one = f"{values['first_attack']} | {values['first_destruction']}"
            else:
                _attack_one = "x | xxxx "
            if values and values["second_attack"] is not None:
                _attack_two = f"{values['second_attack']} | {values['second_destruction']}"
            else:
                _attack_two = "x | xxxx "
            if len(lines.splitlines()) >= max_lines:
                war_data.append(lines)
                lines = ""
            lines += f"`{member.map_position:^3}`  `{_attack_one:<9}  {_attack_two:<9}` `{member.name:<15}`\n"
        if lines:
            war_data.append(lines)

        message = (
            f"**{war.clan.name}** vs **{war.opponent.name}**\n"
            f"**War State: {'Battle Day' if war.state == 'inWar' else 'War Ended'}**\n"
            f"**War Size: {war.team_size} vs {war.team_size}**\n"
            f"**{'Ends in' if war.state == 'inWar' else 'Ended'} "
            f"{human_timedelta(war.end_time.time, brief=True)}**\n"
            f"**Stars:**  `{war.clan.stars}⭐` | `{war.opponent.stars}⭐`\n"
            f"**Destruction:**  `{war.clan.destruction:.2f}` | `{math.trunc(war.opponent.destruction):<6}`\n"
            f"**Attacks Used:** `{war.clan.attacks_used}` | `{war.opponent.attacks_used}`\n"
            f"**{status_message[war.status]}**"
        )
        await interaction.edit_original_message(content=message)
        await interaction.followup.send(content=war_data[0])
        with contextlib.suppress(IndexError):
            await interaction.followup.send(content=war_data[1])

    @app_commands.command(description='Get the the clan current war attack(s) information')
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(member="Discord Member")
    async def attacks(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_clan_tag(interaction, tag, position, member)
        war = await self.get_war(clan_tag)
        if war.state == "preparation":
            await interaction.edit_original_message(
                content=f"**{war.clan} is Currently in Preparation Day Against {war.opponent}**"
            )
            return
        await self.war_attack_say(interaction, war)

    @app_commands.command(description='Get the war attack information for last 10 wars')
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(member="Discord Member")
    async def wardata(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_clan_tag(interaction, tag, position, member)
        clan = await self.get_clan(clan_tag)
        embed = discord.Embed(title=clan.name, url=clan.share_link, color=discord.Colour.green())
        if clan.badge:
            embed.set_thumbnail(url=clan.badge.url)
        await WarView.start(interaction, clan.tag, embed)

    @staticmethod
    def previous_season_dates():
        c_season_start = coc.utils.get_season_start()
        month = int(c_season_start.strftime("%m")) - 1 if int(c_season_start.strftime("%m")) != int("01") else 12
        year = (
            c_season_start.strftime("%Y")
            if int(c_season_start.strftime("%m")) != int("01")
            else int(c_season_start.strftime("%Y")) - 1
        )
        p_season_start = coc.utils.get_season_start(month=int(month), year=int(year))
        return p_season_start, c_season_start

    @app_commands.command(description='Export previous season war data in excel format')
    @app_commands.describe(tag="Clan Tag")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(member="Discord Member")
    async def seasonattacks(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        clan_tag = await self.parse_clan_tag(interaction, tag, position, member)
        clan = await self.get_clan(clan_tag)

        query = """SELECT EXISTS(SELECT 1 FROM clan_war_feed WHERE clan_tag = $1)"""
        fetch = await self.db.fetchrow(query, clan.tag)

        if fetch["exists"] == False:
            raise commands.BadArgument(
                "You must have the war feed enabled to run this command and bot should have tracked at "
                "least one war for the last season."
            )
        date_one, date_two = self.previous_season_dates()
        query = """WITH cte AS
                   (SELECT player_tag, COUNT(player_tag) as attacks_used, SUM(stars) AS total_stars, AVG(destruction)
                   AS average_destruction FROM war_attacks WHERE load_time BETWEEN $1 AND $2 AND clan_tag = $3 GROUP BY
                   player_tag ORDER BY total_stars DESC),
                   cte2 AS (SELECT player_tag AS tag, SUM(attacks_missed) AS attacks_missed FROM war_missed_attacks
                   WHERE load_time BETWEEN $1 AND $2 AND clan_tag = $3 GROUP BY player_tag)
                   SELECT * FROM cte c1 INNER JOIN cte2 c2 ON c1.player_tag = c2.tag
                """
        fetch = await self.db.fetch(query, date_one, date_two, clan.tag)
        if not fetch:
            raise commands.BadArgument(
                "No data found for the clan tag for last season. Please make sure you have war feed enabled and bot "
                "has tracked at least one war of last season"
            )
        await interaction.edit_original_message(
            embed=discord.Embed(description="Generating Excel Data <a:loading:784651381419409408>")
        )

        players_data = {
            n["player_tag"]: [
                n["player_tag"],
                n["attacks_used"],
                n["attacks_missed"],
                n["total_stars"],
                n["average_destruction"],
            ]
            for n in fetch
        }

        final_data = [
            ["Name", "Player Tag", "Attacks Used", "Attacks Missed", "Total Stars", "Avg. Destruction"],
        ]
        async for player in self.coc.get_players(players_data.keys()):
            if data := players_data.get(player.tag):
                data.insert(0, player.name)
                final_data.append(data)

        wb = Workbook()
        ws = wb.active

        for row_data in final_data:
            ws.append(row_data)

        for cell in ["A1", "B1", "C1", "D1", "E1", "F1"]:
            ws[cell].font = Font(bold=True)

        columns = [
            ("A", 19),
            ("B", 17),
            ("C", 17),
            ("D", 17),
            ("E", 13),
            ("F", 17),
        ]
        for column_name, column_width in columns:
            ws.column_dimensions[column_name].width = column_width

        for row, cell_number in itertools.product(ws[1 : ws.max_row], range(6)):
            cell = row[cell_number]
            cell.alignment = Alignment(horizontal="center")

        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"), top=Side(style="thin"), bottom=Side(style="thin")
        )

        colours = random.choice(["CD6155", "EC7063", "AF7AC5", "5DADE2", "48C9B0", "EB984E"])
        for row_count, rows in enumerate(
            ws.iter_rows(min_row=1, max_row=len(final_data), min_col=1, max_col=6), start=1
        ):
            for cell in rows:
                if row_count % 2 != 0:
                    cell.fill = PatternFill(start_color=colours, end_color=colours, fill_type="lightDown")
                else:
                    cell.fill = PatternFill(start_color="ffffff", end_color="ffffff", fill_type="solid")
                cell.border = thin_border
        ws.insert_rows(1, amount=2)
        ws.merge_cells(start_row=1, start_column=1, end_row=2, end_column=6)
        ws["A1"].value = f"{clan.name} Previous Season War Export"
        ws["A1"].font = Font(size=20, bold=True, underline="single", color=colours)
        ws["A1"].alignment = Alignment(horizontal="center")

        wb.save(f"data/war_excel_files/{clan.name.replace('/', '_')}.xlsx")
        await interaction.followup.send(file=discord.File(f"data/war_excel_files/{clan.name.replace('/', '_')}.xlsx"))
        await interaction.edit_original_message(embed=discord.Embed(title=clan.name, url=clan.share_link))


async def setup(bot: ClashFreak) -> None:
    await bot.add_cog(WarAppCommands(bot))
