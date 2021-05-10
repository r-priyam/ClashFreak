from datetime import datetime

import discord

from cogs.utils.emojis import town_hall_emojis, orange_numbers, green_numbers, red_numbers, yellow_numbers
from cogs.utils.time_danny import human_timedelta

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def war_message(war):
    war_clan_composition, war_opponent_composition = {}, {}
    war_clan_composition_send, war_oppo_composition_send, number_emoji = '', '', ''

    if war.state == 'preparation':
        number_emoji = orange_numbers
    if war.state == "inWar":
        if war.status == 'winning':
            number_emoji = green_numbers
        elif war.status == 'losing':
            number_emoji = red_numbers
        elif war.status == 'tied':
            number_emoji = yellow_numbers
    if war.state == 'warEnded':
        if war.status == 'won':
            number_emoji = green_numbers
        elif war.status == 'lost':
            number_emoji = red_numbers
        elif war.status == 'tie':
            number_emoji = yellow_numbers

    for member in war.clan.members:
        if member.town_hall not in war_clan_composition:
            war_clan_composition[member.town_hall] = 0
        war_clan_composition[member.town_hall] += 1

    for member in war.opponent.members:
        if member.town_hall not in war_opponent_composition:
            war_opponent_composition[member.town_hall] = 0
        war_opponent_composition[member.town_hall] += 1

    for x, y in war_clan_composition.items():
        war_clan_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    for x, y in war_opponent_composition.items():
        war_oppo_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    if war.state == 'preparation':
        e = discord.Embed(title="Preparation Day", colour=0xF2800f, timestamp=war.start_time.time)
        e.add_field(name='Our Clan',
                    value=f'[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})', inline=False)
        e.add_field(name='Opponent Clan',
                    value=f'[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})', inline=False)
        e.add_field(name="War Size",
                    value=f"<:members:782883609036062740> {war.team_size} vs {war.team_size}", inline=False)
        e.add_field(name="Rosters",
                    value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                          f"{war_oppo_composition_send}", inline=False)
        e.set_thumbnail(url=war.clan.badge.url)
        e.set_footer(text='Starting ')
        return e
    if war.state == "inWar":
        war_clan_destruction = f"{war.clan.destruction:.2f}"
        war_oppo_destruction = f"{war.opponent.destruction:.2f}"
        size = f"{war.team_size} vs {war.team_size}"
        time = f'Ends in {human_timedelta(war.end_time.time, brief=True)}'

        e = discord.Embed(title="", timestamp=datetime.utcnow())
        if war.status == 'losing':
            e.colour = 0xbe3737
        elif war.status == 'tied':
            e.colour = 0xbe9e37
        elif war.status == 'winning':
            e.colour = 0x54ab3a
        e.add_field(name='Our Clan', value=f'[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})',
                    inline=False)
        e.add_field(name='Opponent Clan',
                    value=f'[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})', inline=False)
        e.add_field(name="War Info", value=f"<:war:782890877000876073> `Battle Day          `\n"
                                           f"<:members:782883609036062740> `{size:20}`\n"
                                           f":clock1: `{time:20}`", inline=False)
        e.add_field(name="War Stats",
                    value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                          f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                          f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                    inline=False)
        e.add_field(name="Rosters", value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                                          f"{war_oppo_composition_send}", inline=False)
        e.set_footer(text=f"Last Updated", icon_url=url)
        e.set_thumbnail(url=war.clan.badge.url)
        return e
    if war.state == 'warEnded':
        size = f"{war.team_size} vs {war.team_size}"
        war_clan_destruction = f"{war.clan.destruction:.2f}"
        war_oppo_destruction = f"{war.opponent.destruction:.2f}"
        e = discord.Embed(title="War Ended", timestamp=datetime.utcnow())
        if war.status == 'lost':
            e.colour = 0xbe3737
        elif war.status == 'tie':
            e.colour = 0xbe9e37
        elif war.status == 'won':
            e.colour = 0x54ab3a
        e.add_field(name='Our Clan', value=f'[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})',
                    inline=False)
        e.add_field(name='Opponent Clan',
                    value=f'[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})', inline=False)
        e.add_field(name="War Size", value=f"<:members:782883609036062740> {size}", inline=False)
        e.add_field(name="War Stats",
                    value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                          f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
                          f"`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                    inline=False)
        e.add_field(name="Rosters",
                    value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                          f"{war_oppo_composition_send}", inline=False)
        e.set_footer(text="Last Updated", icon_url=url)
        e.set_thumbnail(url=war.clan.badge.url)
        return e


async def cwl_prep_message(war, cwl_round):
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

    for x, y in war_clan_composition.items():
        war_clan_composition_send += f"{town_hall_emojis[x]} {orange_numbers[y]} "

    for x, y in war_opponent_composition.items():
        war_oppo_composition_send += f"{town_hall_emojis[x]} {orange_numbers[y]} "

    time = f'{human_timedelta(war.start_time.time, brief=True)} for Battle day'
    e = discord.Embed(title="", colour=0xF2800f, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Against:", value=f"{war.opponent.name} - {war.opponent.tag}",
                inline=False)
    e.add_field(name="War State:",
                value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n"
                      f":clock1: {time}", inline=False)
    e.add_field(name="Rosters", value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                                      f"{war_oppo_composition_send}", inline=False)
    e.set_footer(text=f"Round #{cwl_round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_war_message(war, cwl_round):
    war_clan_composition, war_opponent_composition = {}, {}
    war_clan_composition_send, war_oppo_composition_send, number_emoji = '', '', ''

    if war.state == "inWar":
        if war.status == 'winning':
            number_emoji = green_numbers
        elif war.status == 'losing':
            number_emoji = red_numbers
        elif war.status == 'tied':
            number_emoji = yellow_numbers

    for member in war.clan.members:
        if member.town_hall not in war_clan_composition:
            war_clan_composition[member.town_hall] = 0
        war_clan_composition[member.town_hall] += 1

    for member in war.opponent.members:
        if member.town_hall not in war_opponent_composition:
            war_opponent_composition[member.town_hall] = 0
        war_opponent_composition[member.town_hall] += 1

    for x, y in war_clan_composition.items():
        war_clan_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    for x, y in war_opponent_composition.items():
        war_oppo_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    size = f"{war.team_size} vs {war.team_size}"
    time = f'Ends in {human_timedelta(war.end_time.time, brief=True)}'

    e = discord.Embed(title="", timestamp=datetime.utcnow())
    if war.status == 'losing':
        e.colour = 0xbe3737
    elif war.status == 'tied':
        e.colour = 0xbe9e37
    elif war.status == 'winning':
        e.colour = 0x54ab3a
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Against", value=f"{war.opponent.name} - {war.opponent.tag}\n\n"
                                          f"<:war:782890877000876073> `Battle Day          `\n<:members:782883609036062740> `{size:20}`\n"
                                          f":clock1: `{time:20}`", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Rosters", value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                                      f"{war_oppo_composition_send}", inline=False)
    if war.status == 'winning':
        e.set_footer(text=f"Winning War Round #{cwl_round}", icon_url=url)
    elif war.status == 'tied':
        e.set_footer(text=f"War Tied Round #{cwl_round}", icon_url=url)
    elif war.status == 'losing':
        e.set_footer(text=f"Losing War Round #{cwl_round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_end_message(war, cwl_round):
    war_clan_composition, war_opponent_composition = {}, {}
    war_clan_composition_send, war_oppo_composition_send, number_emoji = '', '', ''
    if war.state == 'warEnded':
        if war.status == 'won':
            number_emoji = green_numbers
        elif war.status == 'lost':
            number_emoji = red_numbers
        elif war.status == 'tie':
            number_emoji = yellow_numbers

    for member in war.clan.members:
        if member.town_hall not in war_clan_composition:
            war_clan_composition[member.town_hall] = 0
        war_clan_composition[member.town_hall] += 1

    for member in war.opponent.members:
        if member.town_hall not in war_opponent_composition:
            war_opponent_composition[member.town_hall] = 0
        war_opponent_composition[member.town_hall] += 1

    for x, y in sorted(war_clan_composition.items(), reverse=True):
        war_clan_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    for x, y in sorted(war_opponent_composition.items(), reverse=True):
        war_oppo_composition_send += f"{town_hall_emojis[x]} {number_emoji[y]} "

    size = f"{war.team_size} vs {war.team_size}"
    time = f'{human_timedelta(war.end_time.time, suffix=False)} ago'
    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    e = discord.Embed(title="", timestamp=datetime.utcnow())
    if war.status == 'lost':
        e.colour = 0xbe3737
    elif war.status == 'tie':
        e.colour = 0xbe9e37
    elif war.status == 'won':
        e.colour = 0x54ab3a
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Ended Against", value=f"{war.opponent.name}({war.opponent.tag})\n\n"
                                                f"<:members:782883609036062740> {size}\n"
                                                f":clock1: {time:<29}", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Rosters", value=f"**{war.clan.name}**\n{war_clan_composition_send}\n**{war.opponent.name}**\n"
                                      f"{war_oppo_composition_send}", inline=False)
    if war.status == 'lost':
        e.set_footer(text=f"War Lost Round #{cwl_round}", icon_url=url)
    elif war.status == 'tie':
        e.set_footer(text=f"War Tied Round #{cwl_round}", icon_url=url)
    elif war.status == 'won':
        e.set_footer(text=f"War Won Round #{cwl_round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def attacks_message(war):
    if war.state == "warEnded":
        numbers = ""
        if war.status == 'lost':
            numbers = red_numbers
        elif war.status == 'tie':
            numbers = yellow_numbers
        elif war.status == 'won':
            numbers = green_numbers
        war_attacks = []
        one_attack = ""
        two_attack = ""
        for a in war.attacks:
            war_attacks.append(a.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f'{numbers[member.map_position]:<3}{member.name:<17}\n'
            else:
                if summary == 2:
                    continue
                else:
                    two_attack += f'{numbers[member.map_position]:<3}{member.name:<17}\n'
        if war.clan.attacks_used == 0:
            text = f"**2 Attacks Missed -**\n{two_attack}"
        elif not one_attack:
            text = f"**2 Attacks Missed -** -\n{two_attack}"
        elif not two_attack:
            text = f"**1 Attack Missed -** -\n{one_attack}"
        elif war.team_size * 2 == war.clan.attacks_used:
            text = "**All attacks are completed..Well done**"
        else:
            text = f"**1 Attack Missed -**\n{one_attack}\n**2 Attacks Missed -**\n{two_attack}"

        e = discord.Embed(
            description=f"**War Ended Against**\n{war.opponent.name}\n\n**War State**\nWar Ended\n\n{text}")
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        return e
