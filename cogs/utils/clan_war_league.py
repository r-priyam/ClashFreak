import discord
from datetime import datetime
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import town_hall_emojis, blue_numbers
from cogs.utils.time_danny import human_timedelta

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return f'Round {i + 1}'


async def cwl_preparation(war, clan_tags):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
    round = await war_rounds(clan_tags, war.opponent.tag)
    e.set_footer(text=f"{round}", icon_url=url)
    return e


async def cwl_war(war, clan_tags):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
    round = await war_rounds(clan_tags, war.opponent.tag)
    if war.status == 'winning':
        e.set_footer(text=f"Winning War {round}", icon_url=url)
    elif war.status == 'tied':
        e.set_footer(text=f"War Tied {round}", icon_url=url)
    elif war.status == 'losing':
        e.set_footer(text=f"Losing War {round}", icon_url=url)
    return e


async def cwl_war_last(war, clan_tags):
    response = {}
    for member in war.clan.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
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
    round = await war_rounds(clan_tags, war.opponent.tag)
    if war.status == 'lost':
        e.set_footer(text=f"War Lost {round}", icon_url=url)
    elif war.status == 'tie':
        e.set_footer(text=f"War Tied {round}", icon_url=url)
    elif war.status == 'won':
        e.set_footer(text=f"War Won {round}", icon_url=url)
    return e


async def cwl_player(war, clan_tag):
    for clan in war.league_group.clans:
        if clan.tag == clan_tag:
            embeds = []
            max_entries = 35
            e = discord.Embed(title="", description="<:join:787300698030342185> `In Game Name     Tag        `\n")
            embeds.append(e)
            for x in sorted(clan.members, key=lambda p: p.town_hall, reverse=True):
                colour = await clan_embed_colour(clan.level)
                if len(e.description.splitlines()) >= max_entries:
                    e = discord.Embed(title="", description="<:join:787300698030342185> `In Game Name     Tag        `\n")
                    embeds.append(e)
                e.description += f'{town_hall_emojis[x.town_hall]:<3} `{x.name:<16} {x.tag:<11}`\n'
                e.colour = colour
                e.set_author(name=f"{clan.name} - {clan_tag}", url=clan.share_link, icon_url=clan.badge.url)
                e.timestamp = datetime.utcnow()
                e.set_footer(text=f"War Against {war.opponent.name}", icon_url=url)
            return embeds


async def cwl_attacks(war, clan_tags, state, oppo_clan, start_time, end_time):
    if state == "preparation":
        time = f'Starts in {human_timedelta(start_time, brief=True, suffix=True)}'
        colour = await clan_embed_colour(war.level)
        e = discord.Embed(timestamp=datetime.utcnow(),
                          colour=colour)
        e.set_author(name=f"{war.name}", icon_url=f"{war.badge.medium}")
        e.add_field(name="Preparation Day Against", value=f"`{oppo_clan.name} - {oppo_clan.tag}`\n**{time}**",
                    inline=False)
        round = await war_rounds(clan_tags, oppo_clan.tag)
        e.set_footer(text=round, icon_url=url)
        return e
    elif state == "inWar":
        time = f'Ends in {human_timedelta(end_time, brief=True, suffix=True)}'
        abcde = {3: "⭐⭐⭐",
                 2: "⭐⭐",
                 0: "🔴",
                 1: "⭐"
                 }
        war_attack = []
        abc = ""
        de = []
        ef = ""
        for attack in war.members:
            war_attack.append(attack.tag)
        for tag in war.attacks:
            de.append(tag.attacker_tag)

        for a in sorted(war.members, key=lambda b: b.map_position, reverse=False):
            if a.tag in de:
                continue
            ef += f'{a.map_position:<3}{a.town_hall:<3}{a.name:<16}\n'

        for a in sorted(war.attacks, key=lambda b: b.attacker.map_position, reverse=False):
            abc += f"{a.attacker.map_position:<3}{a.attacker.town_hall:<3}{a.attacker.name:<16}{a.destruction:<4}{abcde[a.stars]}\n"

        colour = await clan_embed_colour(war.level)
        e = discord.Embed(title=f"Battle Day against {oppo_clan.name}\n**{time}**",
                          timestamp=datetime.utcnow(),
                          colour=colour)
        if len(ef) == 0:
            e.add_field(name="<:green:770283297422835722>**Attack Completed**", value=f'```#  TH In Game Name   %age Stars\n{abc}```', inline=False)
        elif len(abc) == 0:
            e.add_field(name="<:red:770283275246632981>**Not Attacked**", value=f'```#  TH  In Game Name\n{ef}```', inline=False)
        else:
            e.add_field(name="<:green:770283297422835722>**Attack Completed**", value=f'```#  TH In Game Name   %age Stars\n{abc}```', inline=False)
            e.add_field(name="<:red:770283275246632981>**Not Attacked**", value=f'```#  TH  In Game Name\n{ef}```', inline=False)
        e.set_author(name=war.name, icon_url=f'{war.badge.url}')
        round = await war_rounds(clan_tags, oppo_clan.tag)
        e.set_footer(text=round, icon_url=url)
        return e
    else:
        time = f'Ended {human_timedelta(end_time, brief=True, suffix=True)}'
        abcde = {3: "⭐⭐⭐",
                 2: "⭐⭐",
                 0: "🔴",
                 1: "⭐"}
        war_attack = []
        abc = ""
        de = []
        ef = ""
        for attack in war.members:
            war_attack.append(attack.tag)
        for tag in war.attacks:
            de.append(tag.attacker_tag)

        for a in sorted(war.members, key=lambda b: b.map_position, reverse=False):
            if a.tag in de:
                continue
            ef += f'{a.map_position:<3}{a.town_hall:<3}{a.name:<16}\n'

        for a in sorted(war.attacks, key=lambda b: b.attacker.map_position, reverse=False):
            abc += f"{a.attacker.map_position:<3}{a.attacker.town_hall:<3}{a.attacker.name:<16}{a.destruction:<4}{abcde[a.stars]}\n"

        colour = await clan_embed_colour(war.level)
        e = discord.Embed(title=f"War Ended against {oppo_clan.name}\n**{time}**",
                          timestamp=datetime.utcnow(),
                          colour=colour)
        if len(ef) == 0:
            e.add_field(name="<:green:770283297422835722>**Attack Completed**", value=f'```#  TH In Game Name   %age Stars\n{abc}```', inline=False)
        elif len(abc) == 0:
            e.add_field(name="<:red:770283275246632981>**Not Attacked**", value=f'```#  TH  In Game Name\n{ef}```', inline=False)
        else:
            e.add_field(name="<:green:770283297422835722>**Attack Completed**", value=f'```#  TH In Game Name   %age Stars\n{abc}```', inline=False)
            e.add_field(name="<:red:770283275246632981>**Not Attacked**", value=f'```#  TH  In Game Name\n{ef}```', inline=False)
        e.set_author(name=war.name, icon_url=f'{war.badge.url}')
        round = await war_rounds(clan_tags, oppo_clan.tag)
        e.set_footer(text=round, icon_url=url)
        return e


async def cwl_war_test(war, oppo, team_size, end_time, f_text):
    response = {}
    for member in war.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in oppo.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        c += f"{emoji} {emoji_number} "

    war_clan_destruction = f"{war.destruction:.2f}"
    war_oppo_destruction = f"{oppo.destruction:.2f}"
    size = f"{team_size} vs {team_size}"
    time = f'Ends in {human_timedelta(end_time, brief=True, suffix=True)}'
    colour = await clan_embed_colour(war.level)

    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.name}", url=war.share_link, icon_url=war.badge.url)
    e.add_field(name="War Against", value=f"{oppo.name} - {oppo.tag}\n\n"
                                          f"<:war:782890877000876073> `Battle Day          `\n<:members:782883609036062740> `{size:20}`\n"
                                          f":clock1: `{time:20}`", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.stars:>6}` <:star:782926575578382386> `{oppo.stars:<6}`\n"
                      f"`{war.attacks_used:>6}` :crossed_swords: `{oppo.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`", inline=False)
    e.add_field(name="Roaster", value=f"**{war.name}**\n{b[:]}\n**{oppo.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text=f_text)
    return e


async def cwl_preparation_test(war, oppo, team_size, start_time, f_text):
    response = {}
    for member in war.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in oppo.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        c += f"{emoji} {emoji_number} "
    colour = await clan_embed_colour(war.level)
    time = f'{human_timedelta(start_time, brief=True, suffix=True)} for Battle day'
    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.name}", url=war.share_link, icon_url=war.badge.url)
    e.add_field(name="War Against:", value=f"{oppo.name} - {oppo.tag}",
                inline=False)
    e.add_field(name="War State:", value=f"Preparation Day\n<:members:782883609036062740> {team_size} vs {team_size}\n"
                                         f":clock1: {time}", inline=False)
    e.add_field(name="Roaster", value=f"**{war.name}**\n{b[:]}\n**{oppo.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text=f_text)
    return e


async def cwl_war_last_test(war, oppo, team_size, end_time, f_text):
    response = {}
    for member in war.members:
        th = member.town_hall
        if th not in response:
            response[th] = 0
        response[th] += 1
    b = ""
    for i in response:
        a = response[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        b += f"{emoji} {emoji_number} "
    response1 = {}
    for member in oppo.members:
        th = member.town_hall
        if th not in response1:
            response1[th] = 0
        response1[th] += 1
    c = ""
    for i in response1:
        a = response1[i]
        emoji = town_hall_emojis[i]
        emoji_number = blue_numbers[a]
        c += f"{emoji} {emoji_number} "
    size = f"{team_size} vs {team_size}"
    time = f'Ended {human_timedelta(end_time, brief=True, suffix=True)}'
    colour = await clan_embed_colour(war.level)
    war_clan_destruction = f"{war.destruction:.2f}"
    war_oppo_destruction = f"{oppo.destruction:.2f}"
    e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
    e.set_author(name=f"{war.name}", url=war.share_link, icon_url=war.badge.url)
    e.add_field(name="War Ended Against", value=f"{oppo.name}({oppo.tag})\n\n"
                                                f"<:members:782883609036062740> {size}\n"
                                                f":clock1: {time:<29}", inline=False)
    e.add_field(name="War Stats",
                value=f"`{war.stars:>6}` <:star:782926575578382386> `{oppo.stars:<6}`\n"
                      f"`{war.attacks_used:>6}` :crossed_swords: `{oppo.attacks_used:<6}`"
                      f"\n`{war_clan_destruction:>6}` <:destruction:782919990356606976> `{war_oppo_destruction:<6}`", inline=False)
    e.add_field(name="Roaster", value=f"**{war.name}**\n{b[:]}\n**{oppo.name}**\n{c[:]}",
                inline=False)
    e.set_footer(text=f_text)
    return e


class CWL_test(object):
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    async def cwl_total_stars(self, group, clan, clan_tag):
        players = {}
        players_dest = {}
        players_att = {}
        players_star = {}
        async for war in group.get_wars_for_clan(clan_tag):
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

            for member in war.clan.members:
                count = 0
                try:
                    players_att[member.tag] += count + 1
                except KeyError:
                    players_att[member.tag] = count + 1

        sorted_tuples = sorted(players.items(), key=lambda item: item[1], reverse=True)
        sorted_dict = {k: v for k, v in sorted_tuples}
        player_name = ""
        for idx, (i, j) in enumerate(sorted_dict.items()):
            for k, l in players_dest.items():
                for m, n in players_att.items():
                    for o, p in players_star.items():
                        if k == i and k == m and m == o:
                            player = await self.bot.coc.get_player(i)
                            player_name += f'{idx+1:<3}{j:<5}{l:<4}{p:}/{n:<3}{player.name:<16}\n'
        colour_clan = await clan_embed_colour(clan.level)
        if not player_name:
            e = discord.Embed(description="No one attacked yet", timestamp=datetime.utcnow(), colour=colour_clan)
        else:
            e = discord.Embed(description=f"CWL Players Leaderboard\n```#  Stars  % Att.     IGN         \n{player_name}```", timestamp=datetime.utcnow(), colour=colour_clan)
        e.set_author(name=f'{clan.name} {clan.tag}', icon_url=clan.badge.url)
        return e