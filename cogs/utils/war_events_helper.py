from datetime import datetime

import discord

from cogs.utils.emojis import green_numbers, orange_numbers, red_numbers, town_hall_emojis, yellow_numbers
from cogs.utils.time_danny import human_timedelta

url = "https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024"
war_colours = {
    "losing": 0xBE3737,
    "tied": 0xBE9E37,
    "winning": 0x54AB3A,
    "lost": 0xBE3737,
    "tie": 0xBE9E37,
    "won": 0x54AB3A,
}
numbers_emojis = {
    "winning": green_numbers,
    "losing": red_numbers,
    "tied": yellow_numbers,
    "won": green_numbers,
    "lost": red_numbers,
    "tie": yellow_numbers,
}
opponent_numbers = {
    "winning": red_numbers,
    "losing": green_numbers,
    "tied": yellow_numbers,
    "won": red_numbers,
    "lost": green_numbers,
    "tie": yellow_numbers,
}


def composition_format(war_clan, status):
    composition = {}
    message_format = ""
    for member in war_clan.members:
        if member.town_hall not in composition:
            composition[member.town_hall] = 0
        composition[member.town_hall] += 1

    line_break = 0
    emoji = opponent_numbers if war_clan.is_opponent else numbers_emojis
    for town_hall, count in sorted(composition.items(), reverse=True):
        line_break += 1
        message_format += f"{town_hall_emojis[town_hall]} " f"{emoji.get(status, orange_numbers)[count]} "
        if line_break == 5:
            line_break = 0
            message_format += "\n"
    return message_format


async def war_message(war, set_footer=False):
    if war.state == "preparation":
        e = discord.Embed(
            colour=0xE67E22,
        )
        e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
        e.add_field(
            name="Preparation Day Against",
            value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})",
        )
        time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
        e.add_field(
            name="War State",
            value=f"<:members:782883609036062740> {orange_numbers[war.team_size]} "
            f"<:vs:860110595788898305> {orange_numbers[war.team_size]}\n"
            f":hourglass_flowing_sand: Ends in {time}",
            inline=False,
        )
        e.add_field(
            name=f"Clan Rosters\n{war.clan.name}",
            value=f"\u200b{composition_format(war.clan, war.status)}",
            inline=False,
        )
        e.add_field(name=war.opponent.name, value=f"\u200b{composition_format(war.opponent, war.status)}", inline=False)
        if set_footer:
            e.timestamp = datetime.utcnow()
            e.set_footer(text="Starting ")
        return e

    clan_destruction = f"{war.clan.destruction:.2f}"
    opponent_destruction = f"{war.opponent.destruction:.2f}"
    size = (
        f"{numbers_emojis[war.status][war.team_size]} <:vs:860110595788898305> "
        f"{opponent_numbers[war.status][war.team_size]}"
    )
    time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'

    e = discord.Embed(colour=war_colours[war.status])
    e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)

    war_details = (
        f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n"
        f"<:members:782883609036062740> {size}\n:hourglass_flowing_sand: {time}"
    )
    e.add_field(name="War Against" if war.state == "inWar" else "War Ended Against", value=war_details, inline=False)

    war_stats = (
        f"`{war.clan.stars:>6}` <:star:854759881893740555> `{war.opponent.stars:<6}`\n"
        f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
        f"`{clan_destruction:>6}` <:destruction:782919990356606976> `{opponent_destruction:<6}`"
    )
    e.add_field(name="War Stats", value=war_stats, inline=False)

    e.add_field(
        name=f"Clan Rosters\n{war.clan.name}", value=f"\u200b{composition_format(war.clan, war.status)}", inline=False
    )
    e.add_field(name=war.opponent.name, value=f"\u200b{composition_format(war.opponent, war.status)}", inline=False)

    if set_footer:
        e.timestamp = datetime.utcnow()
        e.set_footer(text="Last Updated ")
    else:
        e.set_footer(text=f"{war.status.capitalize()} War", icon_url=url)
    return e


def war_attacks(war):
    if war.type == "random":
        max_attacks = 2
    else:
        max_attacks = max(len(member.attacks) for member in war.clan.members)

    missed_attacks = [
        (member.map_position, member.name, max_attacks - len(member.attacks))
        for member in war.clan.members
        if len(member.attacks) != max_attacks
    ]
    missed_attacks.sort(key=lambda x: x[0])
    print(missed_attacks)

    one_attack = "".join(
        f"{green_numbers[member[0]]:<3}{member[1]:<16}\n" for member in missed_attacks if member[2] == 1
    )
    two_attack = "".join(
        f"{red_numbers[member[0]]:<3}{member[1]:<16}\n" for member in missed_attacks if member[2] != 1
    )
    return one_attack, two_attack


async def cwl_prep_message(war, cwl_round):
    time = f"{human_timedelta(war.start_time.time, brief=True)} for Battle day"
    e = discord.Embed(title="", colour=0xF2800F, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Against:", value=f"{war.opponent.name} - {war.opponent.tag}", inline=False)
    e.add_field(
        name="War State:",
        value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n" f":clock1: {time}",
        inline=False,
    )
    e.add_field(
        name="Rosters",
        value=f"**{war.clan.name}**\n{composition_format(war.clan, war.status)}\n**{war.opponent.name}**\n"
        f"{composition_format(war.opponent, war.status)}",
        inline=False,
    )
    e.set_footer(text=f"Round #{cwl_round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_war_message(war, cwl_round):
    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    size = f"{war.team_size} vs {war.team_size}"
    time = f"Ends in {human_timedelta(war.end_time.time, brief=True)}"

    e = discord.Embed(title="", timestamp=datetime.utcnow())
    e.colour = war_colours[war.status]
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(
        name="War Against",
        value=f"{war.opponent.name} - {war.opponent.tag}\n\n"
        f"<:war:782890877000876073> `Battle Day          `\n"
        f"<:members:782883609036062740> `{size:20}`\n"
        f":clock1: `{time:20}`",
        inline=False,
    )
    e.add_field(
        name="War Stats",
        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
        f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
        f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
        inline=False,
    )
    e.add_field(
        name="Rosters",
        value=f"**{war.clan.name}**\n{composition_format(war.clan, war.status)}\n**{war.opponent.name}**\n"
        f"{composition_format(war.opponent, war.status)}",
        inline=False,
    )
    e.set_footer(text=f"{war.status.capitalize()} War Round #{cwl_round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_end_message(war, cwl_round):
    size = f"{war.team_size} vs {war.team_size}"
    time = f"{human_timedelta(war.end_time.time, suffix=False)} ago"
    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    e = discord.Embed(title="", timestamp=datetime.utcnow())
    e.colour = war_colours[war.status]
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(
        name="War Ended Against",
        value=f"{war.opponent.name}({war.opponent.tag})\n\n"
        f"<:members:782883609036062740> {size}\n"
        f":clock1: {time:<29}",
        inline=False,
    )
    e.add_field(
        name="War Stats",
        value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
        f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
        f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
        inline=False,
    )
    e.add_field(
        name="Rosters",
        value=f"**{war.clan.name}**\n{composition_format(war.clan, war.status)}\n**{war.opponent.name}**\n"
        f"{composition_format(war.opponent, war.status)}",
        inline=False,
    )
    e.set_footer(text=f"War {war.status.capitalize()} Round #{cwl_round}", icon_url=url)
    return e
