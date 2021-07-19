import discord
from discord.ext import commands

from cogs.utils import emojis
from cogs.utils.colours import clan_embed_colour
from cogs.utils.converters import UserWarConverter
from cogs.utils.time_danny import human_timedelta


# noinspection PyBroadException
class War(commands.Cog):
    #  All the classes in this cog, their commands are mentioned over here as
    #  i am not intrested in overridding the default help very much.
    """All commands related to a war

    **`{prefix}attacks`**
    Gives you the clan current war attack(s) information

    **`{prefix}remaining`**
    Gives you the list of remaining attack(s) for the current war of a clan

    **`{prefix}war`**
    Gives you the clan current war information with the basic statistics
    """

    def __init__(self, bot):
        self.bot = bot

    async def clan_war(self, ctx, war):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)

        war_clan_composition, war_opponent_composition = {}, {}
        war_clan_composition_send, war_opponent_composition_send = "", ""
        clan_numbers = {
            "winning": emojis.green_numbers,
            "losing": emojis.red_numbers,
            "tied": emojis.yellow_numbers,
            "won": emojis.green_numbers,
            "lost": emojis.red_numbers,
            "tie": emojis.yellow_numbers,
        }
        opponent_numbers = {
            "winning": emojis.red_numbers,
            "losing": emojis.green_numbers,
            "tied": emojis.yellow_numbers,
            "won": emojis.red_numbers,
            "lost": emojis.green_numbers,
            "tie": emojis.yellow_numbers,
        }
        embed_colours = {
            "winning": 0x2ECC71,
            "losing": 0xE74C3C,
            "tied": 0xF4D03F,
            "won": 0x2ECC71,
            "lost": 0xE74C3C,
            "tie": 0xF1C40F,
        }

        for member in war.clan.members:
            if member.town_hall not in war_clan_composition:
                war_clan_composition[member.town_hall] = 0
            war_clan_composition[member.town_hall] += 1

        for member in war.opponent.members:
            if member.town_hall not in war_opponent_composition:
                war_opponent_composition[member.town_hall] = 0
            war_opponent_composition[member.town_hall] += 1

        line_break = 0
        for town_hall, count in sorted(war_clan_composition.items(), reverse=True):
            line_break += 1
            war_clan_composition_send += (
                f"{emojis.town_hall_emojis[town_hall]} "
                f"{clan_numbers.get(war.status, emojis.orange_numbers)[count]} "
            )
            if line_break == 5:
                line_break = 0
                war_clan_composition_send += "\n"

        line_break = 0
        for town_hall, count in sorted(war_opponent_composition.items(), reverse=True):
            line_break += 1
            war_opponent_composition_send += (
                f"{emojis.town_hall_emojis[town_hall]} "
                f"{opponent_numbers.get(war.status, emojis.orange_numbers)[count]} "
            )
            if line_break == 5:
                line_break = 0
                war_opponent_composition_send += "\n"

        if war.state == "preparation":
            e = discord.Embed(colour=0xE67E22)
            e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
            e.add_field(
                name="Preparation Day Against",
                value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})",
            )
            time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
            e.add_field(
                name="War State",
                value=f"<:members:782883609036062740> {emojis.orange_numbers[war.team_size]} "
                f"<:vs:860110595788898305> {emojis.orange_numbers[war.team_size]}\n"
                f":hourglass_flowing_sand: Ends in {time}",
                inline=False,
            )
            e.add_field(name=f"Clan Rosters\n{war.clan.name}", value=f"\u200b{war_clan_composition_send}", inline=False)
            e.add_field(name=war.opponent.name, value=f"\u200b{war_opponent_composition_send}", inline=False)
            return await msg.edit(embed=e)

        clan_destruction = f"{war.clan.destruction:.2f}"
        opponent_destruction = f"{war.opponent.destruction:.2f}"
        size = (
            f"{clan_numbers[war.status][war.team_size]} <:vs:860110595788898305> "
            f"{opponent_numbers[war.status][war.team_size]}"
        )
        time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'

        e = discord.Embed(colour=embed_colours[war.status])
        e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)

        war_details = (
            f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n"
            f"<:members:782883609036062740> {size}\n:hourglass_flowing_sand: {time}"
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

        e.add_field(name=f"Clan Rosters\n{war.clan.name}", value=f"\u200b{war_clan_composition_send}", inline=False)
        e.add_field(name=war.opponent.name, value=f"\u200b{war_opponent_composition_send}", inline=False)

        text = {
            "winning": "Winning War",
            "won": "Won War",
            "tied": "War Tied",
            "tie": "War Tied",
            "losing": "Losing War",
            "lost": "War Lost",
        }
        e.set_footer(text=text[war.status], icon_url=self.bot.user.avatar_url)
        await msg.edit(embed=e)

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
        await self.clan_war(ctx, war)

    @staticmethod
    async def remaining_attack(ctx, war):
        colour = await clan_embed_colour(war.clan.level)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)

        if war.state == "preparation":
            embed = discord.Embed(description=f"Clan is currently in Preparation day against {war.opponent.name}")
            embed.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            return await msg.edit(embed=embed)

        war_attacks, one_attack, two_attacks = [], "", ""
        for attack in war.attacks:
            war_attacks.append(attack.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f"`{member.map_position:<3}{member.name:<17}`\n"
            elif summary == 2:
                continue
            else:
                two_attacks += f"`{member.map_position:<3}{member.name:<17}`\n"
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
                colour=colour,
            )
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
                colour=colour,
            )
            e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
            await msg.edit(embed=e)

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


def setup(bot):
    bot.add_cog(War(bot))
