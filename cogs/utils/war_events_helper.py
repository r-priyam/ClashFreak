import discord
from cogs.utils.emojis import townhall_emoji, th13numbers
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
from cogs.utils.colours import clan_embed_colour

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def prep_message(war):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "
    colour = await clan_embed_colour(war.clan.level)
    e = discord.Embed(title="Preparation Day", colour=colour, timestamp=war.start_time.time)
    e.add_field(name='Our Clan',
                value=f'**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**', inline=False)
    e.add_field(name='Opponent Clan',
                value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**', inline=False)
    e.add_field(name="War Size",
                value=f"<:members:782883609036062740> {war.team_size} vs {war.team_size}", inline=False)
    e.add_field(name="Roasters", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    e.set_thumbnail(url=war.clan.badge.url)
    e.set_footer(text='Starting At')
    return e


async def battle_message(war):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "

    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    size = f"{war.team_size} vs {war.team_size}"
    time = f'Ends in {human_timedelta(war.end_time.time, brief=True, suffix=True)}'

    e = discord.Embed(title="", timestamp=datetime.utcnow())
    if war.status == 'losing':
        e.colour = 0xbe3737
    elif war.status == 'tied':
        e.colour = 0xbe9e37
    elif war.status == 'winning':
        e.colour = 0x54ab3a
    e.add_field(name='Our Clan', value=f'**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**',
                inline=False)
    e.add_field(name='Opponent Clan',
                value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**', inline=False)
    e.add_field(name="War Info", value=f"<:war:782890877000876073> `Battle Day          `\n"
                                       f"<:members:782883609036062740> `{size:20}`\n"
                                       f":clock1: `{time:20}`", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text=f"Last Updated", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def end_message(war):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "
    size = f"{war.team_size} vs {war.team_size}"

    colour = ''
    if war.status == 'lost':
        colour = 0xbe3737
    elif war.status == 'tie':
        colour = 0xbe9e37
    elif war.status == 'won':
        colour = 0x54ab3a

    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    e = discord.Embed(title="War Ended", colour=colour, timestamp=datetime.utcnow())
    e.add_field(name='Our Clan', value=f'**[{war.clan.name} - {war.clan.tag}]({war.clan.share_link})**',
                inline=False)
    e.add_field(name='Opponent Clan',
                value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**', inline=False)
    e.add_field(name="War Size", value=f"<:members:782883609036062740> {size}", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n"
                      f"`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Roasters", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text="Last Updated", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_prep_message(war, round):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "
    colour = await clan_embed_colour(war.clan.level)
    time = f'{human_timedelta(war.start_time.time, brief=True, suffix=True)} for Battle day'
    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Against:", value=f"{war.opponent.name} - {war.opponent.tag}",
                inline=False)
    e.add_field(name="War State:",
                value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n"
                      f":clock1: {time}", inline=False)
    e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text=f"{round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_war_message(war, round):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "

    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    size = f"{war.team_size} vs {war.team_size}"
    time = f'Ends in {human_timedelta(war.end_time.time, brief=True, suffix=True)}'
    colour = await clan_embed_colour(war.clan.level)

    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Against", value=f"{war.opponent.name} - {war.opponent.tag}\n\n"
                                          f"<:war:782890877000876073> `Battle Day          `\n<:members:782883609036062740> `{size:20}`\n"
                                          f":clock1: `{time:20}`", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    if war.status == 'winning':
        e.set_footer(text=f"Winning War {round}", icon_url=url)
    elif war.status == 'tied':
        e.set_footer(text=f"War Tied {round}", icon_url=url)
    elif war.status == 'losing':
        e.set_footer(text=f"Losing War {round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e


async def cwl_end_message(war, round):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in war.opponent.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = townhall_emoji[i]
        emoji_number = th13numbers[a]
        c += f"{emoji} {emoji_number} "
    size = f"{war.team_size} vs {war.team_size}"
    time = f'{human_timedelta(war.end_time.time, brief=False, suffix=False)} ago'
    colour = await clan_embed_colour(war.clan.level)
    war_clan_destruction = f"{war.clan.destruction:.2f}"
    war_oppo_destruction = f"{war.opponent.destruction:.2f}"
    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
    e.add_field(name="War Ended Against", value=f"{war.opponent.name}({war.opponent.tag})\n\n"
                                                f"<:members:782883609036062740> {size}\n"
                                                f":clock1: {time:<29}", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.clan.stars:>6}` <:star:782926575578382386> `{war.opponent.stars:<6}`\n"
                      f"`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`",
                inline=False)
    e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                inline=False)
    if war.status == 'lost':
        e.set_footer(text=f"War Lost {round}", icon_url=url)
    elif war.status == 'tie':
        e.set_footer(text=f"War Tied {round}", icon_url=url)
    elif war.status == 'won':
        e.set_footer(text=f"War Won {round}", icon_url=url)
    e.set_thumbnail(url=war.clan.badge.url)
    return e