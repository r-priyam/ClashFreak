import discord
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import th13numbers, townhall_emoji

error_colour = 0xb61717

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def war_attack(war):
    colour = await clan_embed_colour(war.clan.level)
    if not war:
        e = discord.Embed(
            title="Error",
            description="Is clan doing CWL? Please check CWL commands for it",
            colour=error_colour
        )
        return e
    if war.is_cwl:
        e = discord.Embed(
            title="Error",
            description="Is clan doing CWL? Please check CWL commands for it",
            colour=error_colour
        )
        return e
    if war.state == "notInWar":
        e = discord.Embed(description='Not in war')
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        return e
    elif war.state == "preparation":
        one = "Preparation Day"
        e = discord.Embed(title="", colour=colour)
        e.add_field(name="War State:", value=one, inline=False)
        e = discord.Embed(title="", colour=colour)
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        e.add_field(name="Preparation Day Against", value=f"`{war.opponent.name} - {war.opponent.tag}`",
                    inline=False)
        return e
    elif war.state == "inWar":
        one = "Battle Day"
        war_attacks = []
        one_attack = ""
        two_attack = ""
        for a in war.attacks:
            war_attacks.append(a.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f'`{member.map_position:<3}{member.name:<17}`\n'
            else:
                if summary == 2:
                    continue
                else:
                    two_attack += f'`{member.map_position:<3}{member.name:<17}`\n'
        if war.clan.attacks_used == 0:
            text = "**War just started and No one attacked yet!**"
        elif not one_attack:
            text = f"**2 Attacks Remaining -**\n{two_attack}"
        elif not two_attack:
            text = f"**1 Attack Remaining -**\n{one_attack}"
        elif war.team_size*2 == war.clan.attacks_used:
            text = "**All attacks are completed..Well done**"
        else:
            text = f"**1 Attack Remaining -**\n{one_attack}\n**2 Attacks Remaining -**\n{two_attack}"

        e = discord.Embed(description=f"**War Against**\n{war.opponent.name}\n\n**War State**\n{one}\n\n{text}", colour=colour)
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        return e
    elif war.state == "warEnded":
        one = "War Ended"
        war_attacks = []
        one_attack = ""
        two_attack = ""
        for a in war.attacks:
            war_attacks.append(a.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f'`{member.map_position:<3}{member.name:<17}`\n'
            else:
                if summary == 2:
                    continue
                else:
                    two_attack += f'`{member.map_position:<3}{member.name:<17}`\n'
        if war.clan.attacks_used == 0:
            text = "**2 Attacks Missed -**\n{two_attack}"
        elif not one_attack:
            text = f"**2 Attacks Missed -** -\n{two_attack}"
        elif not two_attack:
            text = f"**1 Attack Missed -** -\n{one_attack}"
        elif war.team_size * 2 == war.clan.attacks_used:
            text = "**All attacks are completed..Well done**"
        else:
            text = f"**1 Attack Missed -**\n{one_attack}\n**2 Attacks Missed -**\n{two_attack}"

        e = discord.Embed(description=f"**War Ended Against**\n{war.opponent.name}\n\n**War State**\n{one}\n\n{text}",
                          colour=colour)
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        return e


async def clan_war(war):
    if not war:
        e = discord.Embed(
            title="Error",
            description="Is clan doing CWL? Please check CWL commands for it",
            colour=error_colour
        )
        return e
    if war.is_cwl:
        e = discord.Embed(
            title="Error",
            description="Is clan doing CWL? Please check CWL commands for it",
            colour=error_colour
        )
        return e
    if war.state == "notInWar":
        e = discord.Embed(description='Not in war')
        e.set_author(name=f"{war.clan.name}", icon_url=f"{war.clan.badge.medium}")
        return e
    elif war.state == "preparation":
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
        e.add_field(name="War State:", value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n"
                                             f":clock1: {time}", inline=False)
        e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                    inline=False)
        return e
    elif war.state == "inWar":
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
                          f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`", inline=False)
        e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                    inline=False)
        if war.status == 'winning':
            e.set_footer(text=f"Winning War", icon_url=url)
        elif war.status == 'tied':
            e.set_footer(text=f"War Tied", icon_url=url)
        elif war.status == 'losing':
            e.set_footer(text=f"Losing War", icon_url=url)
        return e
    elif war.state == "warEnded":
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
                          f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`", inline=False)
        e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                    inline=False)
        if war.status == 'lost':
            e.set_footer(text="War Lost", icon_url=url)
        elif war.status == 'tie':
            e.set_footer(text="War Tied", icon_url=url)
        elif war.status == 'won':
            e.set_footer(text="War Won", icon_url=url)
        return e