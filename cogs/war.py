from __future__ import annotations

import random
from typing import Optional

import coc
import discord
from discord.ext import commands
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from bot import ClashFreak
from cogs.utils.colours import clan_embed_colour
from cogs.utils.converters import UserClanConverter, UserWarConverter
from cogs.utils.time_danny import format_relative, human_timedelta
from cogs.utils.war_events_helper import war_attacks, war_message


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
        fetch = await self.view.ctx.db.fetchrow(query, self.view.war_id)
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
    def __init__(self, ctx, clan_tag, war_data):
        super().__init__(timeout=300)
        self.add_item(WarSelect(war_data))
        self.ctx = ctx
        self.clan_tag = clan_tag
        self.message: Optional[discord.Message] = None
        self.war_id: Optional[int] = None

    async def on_timeout(self) -> None:
        if self.message:
            await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id in (*self.ctx.bot.owner_ids, self.ctx.author.id):
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @classmethod
    async def start(cls, ctx, clan_tag, embed):
        query = """SELECT opponent_name, war_id FROM war_records WHERE clan_tag = $1 ORDER BY end_time DESC LIMIT 11"""
        fetch = await ctx.db.fetch(query, clan_tag)
        if not fetch or len(fetch) <= 1:
            raise commands.BadArgument(
                "You must have the war feed enabled to run this command and bot should have tracked at least one war."
            )
        self = cls(ctx, clan_tag, [(n["war_id"], n["opponent_name"]) for n in fetch])
        self.message = await ctx.send(embed=embed, view=self)
        return self


class War(commands.Cog):
    """Clan War related commands.

    **`{prefix}attacks`**
    Gives you the clan current war attack(s) information

    **`{prefix}remaining`**
    Gives you the list of remaining attack(s) for the current war of a clan

    **`{prefix}war`**
    Gives you the clan current war information with the basic statistics

    **`{prefix}wardata`**
    Gives you the war attacks information for last 10 wars.
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="war", id=782890877000876073)

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def war(self, ctx, *args):
        """Gives you the clan current war information with the basic statistics.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}war`
        <:02:813801187992141824>`{prefix}war #2RUYVJVU`
        <:03:813801187882172466>`{prefix}war Nick_`
        <:04:813801188809375764>`{prefix}war @Nick_#8044`
        <:05:813801189417156638>`{prefix}war 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserWarConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        await msg.edit(embed=await war_message(war))

    @staticmethod
    async def remaining_attack(ctx, war):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)

        if war.state == "preparation":
            embed = discord.Embed(description=f"Clan is currently in Preparation day against {war.opponent.name}")
            embed.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            return await msg.edit(embed=embed)

        one, two = war_attacks(war)
        if len(one) > 0:
            embed = discord.Embed(colour=await clan_embed_colour(war.clan.level))
            embed.title = war.clan.name
            embed.url = war.clan.share_link
            embed.set_thumbnail(url=war.clan.badge.small)
            text = "Remaining" if war.state != "warEnded" else "Missed"
            embed.description = f"War against: {war.opponent.name}\n\n**One Attack {text}:**\n{one}"
            await msg.edit(embed=embed)

        if len(two) > 0:
            embed = discord.Embed(colour=await clan_embed_colour(war.clan.level))
            embed.title = war.clan.name
            embed.url = war.clan.share_link
            embed.set_thumbnail(url=war.clan.badge.small)
            text = "Remaining" if war.state != "warEnded" else "Missed"
            embed.description = f"War against: {war.opponent.name}\n\n**Two Attacks {text}:**\n{two}"
            if len(one) > 0:
                await ctx.send(embed=embed)
            else:
                await msg.edit(embed=embed)

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def remaining(self, ctx, *args):
        """Gives you the list of remaining attack(s) for the current war of a clan.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}remaining`
        <:02:813801187992141824>`{prefix}remaining #2RUYVJVU`
        <:03:813801187882172466>`{prefix}remaining Nick_`
        <:04:813801188809375764>`{prefix}remaining @Nick_#8044`
        <:05:813801189417156638>`{prefix}remaining 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserWarConverter().convert(ctx, *args)
        await self.remaining_attack(ctx, war)

    @staticmethod
    async def war_attack_say(ctx, war):
        if war.state == "preparation":
            return await ctx.send(f"**{war.clan.name} is Currently in Preparation Day Against {war.opponent.name}**")

        war_clan_destruction = f"{war.clan.destruction:.2f}"
        war_opponent_destruction = f"{war.opponent.destruction:.2f}"
        status_message = {
            "winning": "You Are Winning The War",
            "won": "You Won The War",
            "tied": "War Tied",
            "tie": "War Tied",
            "losing": "You Are Losing The War",
            "lost": "You Lost The War",
        }

        message = (
            f"**{war.clan.name}** vs **{war.opponent.name}**\n"
            f"**War State: {'Battle Day' if war.state == 'inWar' else 'War Ended'}**\n"
            f"**War Size: {war.team_size} vs {war.team_size}**\n"
            f"**{'Ends in' if war.state == 'inWar' else 'Ended'} "
            f"{human_timedelta(war.end_time.time, brief=True)}**\n"
            f"**Stars:**  `{war.clan.stars}⭐` | `{war.opponent.stars}⭐`\n"
            f"**Destruction:**  `{war_clan_destruction}` | `{war_opponent_destruction:<6}`\n"
            f"**Attacks Used:** `{war.clan.attacks_used}` | `{war.opponent.attacks_used}`\n"
            f"**{status_message[war.status]}**"
        )

        attacks = {}
        data = [
            (
                attack.attacker.name,
                attack.attacker_tag,
                attack.stars,
                attack.destruction,
            )
            for attack in war.clan.attacks
        ]

        for name, tag, stars, percentage in data:
            if tag in attacks:
                attack_one = attacks.get(tag)
                if attack_one and attack_one["first_attack"] and attack_one["first_destruction"] is not None:
                    attacks[tag] = {
                        "name": name,
                        "first_attack": stars,
                        "first_destruction": f"{percentage}%",
                        "second_attack": attack_one["first_attack"],
                        "second_destruction": f'{attack_one["first_destruction"]}',
                    }
            else:
                attacks[tag] = {
                    "name": name,
                    "first_attack": stars,
                    "first_destruction": f"{percentage}%",
                    "second_attack": None,
                    "second_destruction": None,
                }

        war_data = []
        max_lines = 26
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
        await ctx.send(message)
        await ctx.send(war_data[0])
        try:
            await ctx.send(war_data[1])
        except IndexError:
            return

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def attacks(self, ctx, *args):
        """Gives you the clan current war attack(s) information.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}attacks`
        <:02:813801187992141824>`{prefix}attacks #2RUYVJVU`
        <:03:813801187882172466>`{prefix}attacks Nick_`
        <:04:813801188809375764>`{prefix}attacks @Nick_#8044`
        <:05:813801189417156638>`{prefix}attacks 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        war = await UserWarConverter().convert(ctx, *args)
        await self.war_attack_say(ctx, war)

    @attacks.before_invoke
    async def attacks_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return

    @commands.command()
    async def wardata(self, ctx, *args):
        """Gives you the war attacks information for last 10 wars.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}wardata`
        <:02:813801187992141824>`{prefix}wardata #2RUYVJVU`
        <:03:813801187882172466>`{prefix}wardata Nick_`
        <:04:813801188809375764>`{prefix}wardata @Nick_#8044`
        <:05:813801189417156638>`{prefix}wardata 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """

        clan = await UserClanConverter().convert(ctx, *args)
        if not isinstance(clan, coc.Clan):
            return

        if not clan:
            raise commands.BadArgument("I can't find the clan for the provided data.")

        embed = discord.Embed(color=discord.Colour.green())
        embed.title = clan.name
        embed.url = clan.share_link
        if clan.badge:
            embed.set_thumbnail(url=clan.badge.url)
        await WarView.start(ctx, clan.tag, embed)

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

    @commands.command()
    async def seasonattacks(self, ctx, *args):
        """Gives you the previous season war data in excel sheet format

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}seasonattacks`
        <:02:813801187992141824>`{prefix}seasonattacks #2RUYVJVU`
        <:03:813801187882172466>`{prefix}seasonattacks Nick_`
        <:04:813801188809375764>`{prefix}seasonattacks @Nick_#8044`
        <:05:813801189417156638>`{prefix}seasonattacks 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        clan = await UserClanConverter().convert(ctx, *args)
        if not isinstance(clan, coc.Clan):
            return

        if not clan:
            raise commands.BadArgument("I can't find the clan for the provided data.")

        query = """SELECT EXISTS(SELECT 1 FROM clan_war_feed WHERE clan_tag = $1)"""
        fetch = await ctx.db.fetchrow(query, clan.tag)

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
        fetch = await ctx.db.fetch(query, date_one, date_two, clan.tag)
        if not fetch:
            raise commands.BadArgument(
                "No data found for the clan tag for last season. Please make sure you have war feed enabled and bot "
                "has tracked at least one war of last season"
            )

        message = await ctx.send(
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
        async for player in ctx.coc.get_players(players_data.keys()):
            data = players_data.get(player.tag)
            if data:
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

        for row in ws[1 : ws.max_row]:
            for cell_number in range(6):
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
        await ctx.send(file=discord.File(f"data/war_excel_files/{clan.name.replace('/', '_')}.xlsx"))
        embed = discord.Embed()
        embed.title = clan.name
        embed.url = clan.share_link
        await message.edit(embed=embed)


async def setup(bot):
    await bot.add_cog(War(bot))
