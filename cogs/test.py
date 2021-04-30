import logging
import time

import coc
import discord
from discord.ext import commands
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.styles import Font

log = logging.getLogger(__name__)


class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def abc(self, ctx):
        start = time.perf_counter()
        halls = {}
        clan = await ctx.coc.get_clan('#8uqc2rvy')
        async for member in clan.get_detailed_members(cls=CustomClanMember):
            # if member.town_hall not in halls
            try:
                halls[member.town_hall] += 1
            except KeyError:
                halls[member.town_hall] = 0
        end = time.perf_counter()
        print({(time.perf_counter() - start) * 1000})
        print(halls)

    @commands.command()
    async def test(self, ctx):
        data = {}
        opponent_tags = []
        final_data = []
        stars = {}
        total_destruction = {}
        defense_percentage = {}
        defence_take = {}

        war_attacks_one, war_attacks_two, war_attacks_three, war_attacks_four, war_attacks_five, war_attacks_six, war_attacks_seven \
            = {}, {}, {}, {}, {}, {}, {}
        helper = {1: war_attacks_one, 2: war_attacks_two, 3: war_attacks_three, 4: war_attacks_four,
                  5: war_attacks_five, 6: war_attacks_six, 7: war_attacks_seven}

        group = await self.bot.coc.get_league_group("#8LYLGJRJ")

        for clan in group.clans:
            if clan.tag == "#8LYLGJRJ":
                for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                    data[x.tag] = {'name': x.name, 'town_hall': x.town_hall}

        async for war in group.get_wars_for_clan("#8LYLGJRJ"):
            opponent_tags.append(war.opponent.tag)

        async for war in group.get_wars_for_clan("#8LYLGJRJ"):
            for i in range(0, 7):
                for member in war.clan.members:
                    if war.opponent.tag == opponent_tags[i]:
                        war_attacks = helper[i + 1]
                        war_attacks[member.tag] = war_attacks.get(member.tag, 0) + member.star_count

        async for war in group.get_wars_for_clan("#8LYLGJRJ"):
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
            final_data.append(
                [y['name'], x, y['town_hall'], *[helper[i].get(x, "x") for i in helper], stars.get(x, 'x'),
                 total_destruction.get(x, 'x'), defence_take.get(x, 'x'), defense_percentage.get(x, 'x')])

        final_data.insert(0,
                          ['Player Name', 'Player Tag', 'Town Hall', 'War 1 Star(s)', 'War 2 Star(s)', 'War 3 Star(s)',
                           'War 4 Star(s)', 'War 5 Star(s)', 'War 6 Star(s)', 'War 7 Star(s)', 'Total Stars',
                           'Total Destruction', 'Defence Take', 'Total Defence'])

        wb = Workbook()
        ws = wb.active

        for row in final_data:
            ws.append(row)

        ws['A1'].font = Font(bold=True)
        ws['B1'].font = Font(bold=True)
        ws['C1'].font = Font(bold=True)
        ws['D1'].font = Font(bold=True)
        ws['E1'].font = Font(bold=True)
        ws['F1'].font = Font(bold=True)
        ws['G1'].font = Font(bold=True)
        ws['H1'].font = Font(bold=True)
        ws['I1'].font = Font(bold=True)
        ws['J1'].font = Font(bold=True)
        ws['K1'].font = Font(bold=True)
        ws['L1'].font = Font(bold=True)
        ws['L1'].font = Font(bold=True)
        ws['N1'].font = Font(bold=True)

        ws.column_dimensions['A'].width = 19
        ws.column_dimensions['B'].width = 17
        ws.column_dimensions['C'].width = 9
        ws.column_dimensions['D'].width = 12.5
        ws.column_dimensions['E'].width = 12.5
        ws.column_dimensions['F'].width = 12.5
        ws.column_dimensions['G'].width = 12.5
        ws.column_dimensions['H'].width = 12.5
        ws.column_dimensions['I'].width = 12.5
        ws.column_dimensions['J'].width = 12.5
        ws.column_dimensions['K'].width = 10
        ws.column_dimensions['L'].width = 16
        ws.column_dimensions['M'].width = 14
        ws.column_dimensions['N'].width = 14

        for row in ws[1:ws.max_row]:
            for cell_number in range(14):
                cell = row[cell_number]
                cell.alignment = Alignment(horizontal='center')

        wb.save("test.xlsx")
        await ctx.send(file=discord.File(f"test.xlsx"))


def setup(bot):
    bot.add_cog(Experiment(bot))
