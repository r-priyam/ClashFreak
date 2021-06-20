from datetime import datetime

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import custom_error
from cogs.utils import emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.time_danny import human_timedelta


# noinspection PyBroadException
class War(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, custom_error.DatabaseError):
            embed = discord.Embed(title="Error", colour=ctx.red)
            embed.description = f"No Clan is Linked to your profile or to this channel. To link one please do " \
                                f"`{ctx.prefix}add clan #ClanTag` for Profile and `{ctx.prefix}link #ClanTag` " \
                                f"for channel.\nTo look for an individual clan run " \
                                f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`"
            await ctx.send(embed=embed)
        elif isinstance(error, custom_error.WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No clan is linked at the position you have provided to your profile. "
                f"Run `{ctx.prefix}userinfo` to check the position of linked clans. To link a new clan use "
                f"`{ctx.prefix}add clan #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, custom_error.PrivateWarLogError):
            embed = ctx.error_helper.error_embed(description="Clan war log is private! To obtain any regular war data "
                                                             "war log should be public.")
            await ctx.send(embed=embed)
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
                    raise custom_error.DatabaseError()
                clan_tag = [n[0] for n in fetch][0]
            else:
                clan_tag = [n[0] for n in fetch_channel][0]
            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise custom_error.NotFoundError()
            except coc.PrivateWarLog:
                raise custom_error.PrivateWarLogError()
            return war
        elif clan_tag is not position is None:
            if clan_tag.isdigit() and len(str(clan_tag)) < 3:
                if int(clan_tag) == 0:
                    raise custom_error.ZeroPositionError()
                if not fetch:
                    raise custom_error.DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise custom_error.WrongPositionError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise custom_error.NotFoundError()
                except coc.PrivateWarLog:
                    raise custom_error.PrivateWarLogError()
                return war
            elif clan_tag.isdigit() and len(str(clan_tag)) > 13:
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(clan_tag))
                if not fetch:
                    raise custom_error.DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise custom_error.NotFoundError()
                except coc.PrivateWarLog:
                    raise custom_error.PrivateWarLogError()
                return war
            elif clan_tag.startswith('<@') and clan_tag.endswith('>'):
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]))
                except ValueError:
                    raise custom_error.InvalidArgumentError()
                if not fetch:
                    raise custom_error.DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise custom_error.NotFoundError()
                except coc.PrivateWarLog:
                    raise custom_error.PrivateWarLogError()
                return war
            elif clan_tag[0] == '-':
                raise custom_error.NegativeError()
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    raise custom_error.WrongTagError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise custom_error.NotFoundError()
                except coc.PrivateWarLog:
                    raise custom_error.PrivateWarLogError()
                return war
        else:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]) if clan_tag.startswith('<@') else int(clan_tag))
            except ValueError:
                raise custom_error.InvalidArgumentError()
            if not fetch:
                raise custom_error.DetailsNotFoundError()
            try:
                clan_tag = [n[0] for n in fetch][int(position) - 1]
            except IndexError:
                raise custom_error.DetailsNotFoundError()
            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise custom_error.NotFoundError()
            except coc.PrivateWarLog:
                raise custom_error.PrivateWarLogError()
            return war

    async def clan_war(self, ctx, war):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        if not war:
            embed = ctx.error_helper.error_embed(
                description="Is clan doing CWL? Please check CWL commands for it")
            return await msg.edit(embed=embed)
        elif war.is_cwl:
            embed = ctx.error_helper.error_embed(
                description="Is clan doing CWL? Please check CWL commands for it")
            return await msg.edit(embed=embed)
        elif war.state == "notInWar":
            embed = ctx.error_helper.error_embed(
                description="Looks like Clan is currently Not In War")
            return await msg.edit(embed=embed)

        war_clan_composition, war_opponent_composition = {}, {}
        war_clan_composition_send, war_oppo_composition_send = '', ''

        for member in war.clan.members:
            if member.town_hall not in war_clan_composition:
                war_clan_composition[member.town_hall] = 0
            war_clan_composition[member.town_hall] += 1

        for member in war.opponent.members:
            if member.town_hall not in war_opponent_composition:
                war_opponent_composition[member.town_hall] = 0
            war_opponent_composition[member.town_hall] += 1

        if war.state == 'preparation':
            clan_emoji = emojis.orange_numbers
            opponent_emoji = emojis.orange_numbers
            text = None
            colour = 0xF2800f
        elif war.state == 'inWar':
            if war.status == 'winning':
                clan_emoji = emojis.green_numbers
                opponent_emoji = emojis.red_numbers
                text = 'Winning War'
                colour = 0x54ab3a
            elif war.status == 'losing':
                clan_emoji = emojis.red_numbers
                opponent_emoji = emojis.green_numbers
                text = 'Losing War'
                colour = 0xbe3737
            else:
                clan_emoji = emojis.orange_numbers
                opponent_emoji = emojis.orange_numbers
                text = 'War Tied'
                colour = 0xbe9e37
        else:
            if war.status == 'won':
                clan_emoji = emojis.green_numbers
                opponent_emoji = emojis.red_numbers
                text = 'War Won'
                colour = 0x54ab3a
            elif war.status == 'lost':
                clan_emoji = emojis.red_numbers
                opponent_emoji = emojis.green_numbers
                text = 'War Lost'
                colour = 0xbe3737
            else:
                clan_emoji = emojis.orange_numbers
                opponent_emoji = emojis.orange_numbers
                text = 'War Tied'
                colour = 0xbe9e37

        line_break = 0
        for town_hall, count in sorted(war_clan_composition.items(), reverse=True):
            line_break += 1
            war_clan_composition_send += f"{emojis.town_hall_emojis[town_hall]} {clan_emoji[count]} "
            if line_break == 5:
                line_break = 0
                war_clan_composition_send += "\n"

        line_break = 0
        for town_hall, count in sorted(war_opponent_composition.items(), reverse=True):
            line_break += 1
            war_oppo_composition_send += f"{emojis.town_hall_emojis[town_hall]} {opponent_emoji[count]} "
            if line_break == 5:
                line_break = 0
                war_oppo_composition_send += "\n"

        if war.state == "preparation":
            time = f'{human_timedelta(war.start_time.time, brief=True)} for Battle day'
            e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Against:", value=f"{war.opponent.name} - {war.opponent.tag}",
                        inline=False)
            e.add_field(name="War State:",
                        value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n"
                              f":clock1: {time}", inline=False)
            e.add_field(name="Clans Rosters",
                        value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                              f"{war_oppo_composition_send}", inline=False)
            return await msg.edit(embed=e)
        elif war.state == "inWar":
            clan_destruction = f"{war.clan.destruction:.2f}"
            oppo_destruction = f"{war.opponent.destruction:.2f}"
            size = f"{war.team_size} vs {war.team_size}"
            time = f'Ends in {human_timedelta(war.end_time.time, brief=True)}'

            e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Against", value=f"{war.opponent.name} - {war.opponent.tag}\n\n"
                                                  f"<:war:782890877000876073> `Battle Day          `\n"
                                                  f"<:members:782883609036062740> `{size:20}`\n"
                                                  f":clock1: `{time:20}`", inline=False)
            e.add_field(name="War Stats",
                        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                              f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
                              f"`{clan_destruction:>6}` <:destruction:782919990356606976> `{oppo_destruction:<6}`",
                        inline=False)
            e.add_field(name="Clans Rosters",
                        value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                              f"{war_oppo_composition_send}", inline=False)
            e.set_footer(text=text, icon_url=self.bot.user.avatar_url)
            await msg.edit(embed=e)
        elif war.state == "warEnded":
            size = f"{war.team_size} vs {war.team_size}"
            time = f'{human_timedelta(war.end_time.time, suffix=False)} ago'
            clan_destruction = f"{war.clan.destruction:.2f}"
            oppo_destruction = f"{war.opponent.destruction:.2f}"
            e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(name="War Ended Against", value=f"{war.opponent.name}({war.opponent.tag})\n\n"
                                                        f"<:members:782883609036062740> {size}\n"
                                                        f":clock1: {time:<29}", inline=False)
            e.add_field(name="War Stats",
                        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                              f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
                              f"`{clan_destruction:>6}` <:destruction:782919990356606976> `{oppo_destruction:<6}`",
                        inline=False)
            e.add_field(name="Rosters",
                        value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                              f"{war_oppo_composition_send}", inline=False)
            e.set_footer(text=text, icon_url=self.bot.user.avatar_url)
            return await msg.edit(embed=e)

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def war(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        await self.clan_war(ctx, war)

    @staticmethod
    async def remaining_attack(ctx, war):
        colour = await clan_embed_colour(war.clan.level)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        if not war:
            embed = ctx.error_helper.error_embed(
                description="Is clan doing CWL? Please check CWL commands for it")
            return await msg.edit(embed=embed)
        elif war.is_cwl:
            embed = ctx.error_helper.error_embed(
                description="Is clan doing CWL? Please check CWL commands for it")
            return await msg.edit(embed=embed)
        elif war.state == "notInWar":
            embed = ctx.error_helper.error_embed(
                description="Looks like Clan is currently Not In War")
            return await msg.edit(embed=embed)
        elif war.state == "preparation":
            embed = discord.Embed(description=f'Clan is currently in Preparation day against {war.opponent.name}')
            embed.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            return await msg.edit(embed=embed)

        war_attacks, one_attack, two_attacks = [], "", ""
        for attack in war.attacks:
            war_attacks.append(attack.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f'`{member.map_position:<3}{member.name:<17}`\n'
            else:
                if summary == 2:
                    continue
                else:
                    two_attacks += f'`{member.map_position:<3}{member.name:<17}`\n'
        if war.state == "inWar":
            if war.clan.attacks_used == 0:
                text = "**War just started and No one attacked yet!**"
            elif not one_attack:
                text = f"**2 Attacks Remaining -**\n{two_attacks}"
            elif not two_attacks:
                text = f"**1 Attack Remaining -**\n{one_attack}"
            elif war.team_size * 2 == war.clan.attacks_used:
                text = "**All attacks are completed..Well done**"
            else:
                text = f"**1 Attack Remaining -**\n{one_attack}\n**2 Attacks Remaining -**\n{two_attacks}"

            e = discord.Embed(
                description=f"**War Against**\n{war.opponent.name}\n\n**War State**\nBattle Day\n\n{text}",
                colour=colour)
            e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            await msg.edit(embed=e)
        elif war.state == "warEnded":
            if war.clan.attacks_used == 0:
                text = f"**2 Attacks Missed -**\n{two_attacks}"
            elif not one_attack:
                text = f"**2 Attacks Missed -** -\n{two_attacks}"
            elif not two_attacks:
                text = f"**1 Attack Missed -** -\n{one_attack}"
            elif war.team_size * 2 == war.clan.attacks_used:
                text = "**All attacks are completed..Well done**"
            else:
                text = f"**1 Attack Missed -**\n{one_attack}\n**2 Attacks Missed -**\n{two_attacks}"
            e = discord.Embed(
                description=f"**War Ended Against**\n{war.opponent.name}\n\n**War State**\nWar Ended\n\n{text}",
                colour=colour)
            e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            await msg.edit(embed=e)

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def remaining(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        await self.remaining_attack(ctx, war)

    @staticmethod
    async def war_attack_say(ctx, war):
        if war.is_cwl:
            return await ctx.send(f'Is clan doing CWL? Run {ctx.prefix}help cwl for CWL commands.')
        if war is None:
            return await ctx.send(
                f"Looks like Clan isn't in war or Clan in CWL? Please run {ctx.prefix}help cwl for CWL "
                "commands.")
        else:
            if war.state == "notInWaR":
                embed = ctx.error_helper.error_embed(description="Looks like Clan is currently Not In War")
                await ctx.send(embed=embed)
                return
            if war.state == "preparation":
                await ctx.send(f"**{war.clan.name} is Currently in Preparation Day Against {war.opponent.name}**")
                return
            status_message = ""
            if war.state == 'inWar':
                state = "Battle Day"
                war_timer = f"War Ends In: {human_timedelta(war.end_time.time, suffix=False)}"
                if war.status == 'winning':
                    status_message = "You're Winning The War!"
                elif war.status == 'tied':
                    status_message = "War Tied!"
                elif war.status == 'losing':
                    status_message = "You're Losing The War!"
            else:
                state = "War Ended"
                war_timer = f"War Ended: {human_timedelta(war.end_time.time, suffix=False)} Ago!"
                if war.status == 'won':
                    status_message = "You Won The War!"
                elif war.status == 'tie':
                    status_message = "War Tied!"
                elif war.status == 'lost':
                    status_message = "You Lost The War!"

            war_clan_destruction = f"{war.clan.destruction:.2f}"
            war_oppo_destruction = f"{war.opponent.destruction:.2f}"
            message = f"**{war.clan.name}** vs **{war.opponent.name}**\n" \
                      f"**War State: {state}**\n" \
                      f"**War Size: {war.team_size} vs {war.team_size}**\n" \
                      f"**{war_timer}**\n" \
                      f"**Stars:**  `{war.clan.stars}⭐` | `{war.opponent.stars}⭐`\n" \
                      f"**Destruction:**  `{war_clan_destruction}` | `{war_oppo_destruction:<6}`\n" \
                      f"**Attacks Used:** `{war.clan.attacks_used}` | `{war.opponent.attacks_used}`\n" \
                      f"**{status_message}**"

            data = []
            attacks = {}
            for attack in war.clan.attacks:
                data.append((attack.attacker.name, attack.attacker_tag, attack.stars, attack.destruction))

            for name, tag, stars, percentage in data:
                if tag in attacks:
                    attack_one = attacks.get(tag)
                    if attack_one and attack_one['first_attack'] and attack_one['first_destruction'] is not None:
                        attacks[tag] = {"name": name, "first_attack": stars, "first_destruction": f'{percentage}%',
                                        "second_attack": attack_one["first_attack"],
                                        "second_destruction": f'{attack_one["first_destruction"]}'}
                else:
                    attacks[tag] = {"name": name, "first_attack": stars, "first_destruction": f'{percentage}%',
                                    "second_attack": None, "second_destruction": None}

            war_details = []
            max_lines = 26
            lines = "**` # `**  **`Attack 1   Attack 2 `** **`     IGN       `**\n"
            for member in war.clan.members:
                values = attacks.get(member.tag)

                if values:
                    if values['first_attack'] is not None:
                        _attack_one = f"{values['first_attack']} | {values['first_destruction']}"
                    else:
                        _attack_one = 'x | xxxx '
                else:
                    _attack_one = 'x | xxxx '

                if values:
                    if values['second_attack'] is not None:
                        _attack_two = f"{values['second_attack']} | {values['second_destruction']}"
                    else:
                        _attack_two = 'x | xxxx '
                else:
                    _attack_two = 'x | xxxx '

                if len(lines.splitlines()) >= max_lines:
                    data.append(lines)
                    lines = ""
                lines += f"`{member.map_position:^3}`  `{_attack_one:<9}  {_attack_two:<9}` `{member.name:<15}`\n"
            if lines:
                war_details.append(lines)
            await ctx.send(message)
            await ctx.send(war_details[0])
            try:
                await ctx.send(war_details[1])
            except IndexError:
                return

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def attacks(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        await self.war_attack_say(ctx, war)

    @attacks.before_invoke
    async def attacks_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return


def setup(bot):
    bot.add_cog(War(bot))
