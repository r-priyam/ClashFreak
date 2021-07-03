import discord

from cogs.utils.converters import ClanWarLeagueHelper
from cogs.utils.time_danny import human_timedelta


async def cwl_war(ctx, war, data):
    if war.state == 'preparation':
        e = discord.Embed(colour=data.embed_colour)
        e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
        e.add_field(name="Preparation Day Against",
                    value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})")
        time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
        e.add_field(name="War State",
                    value=f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: Ends in {time}",
                    inline=False)
        e.add_field(name=f'Clan Rosters\n{war.clan.name}', value=f'\u200b{data.clan_composition}', inline=False)
        e.add_field(name=war.opponent.name, value=f'\u200b{data.opponent_composition}', inline=False)
        e.set_footer(text=f'Round #{await data.round_number}')
        return e

    clan_destruction = f"{war.clan.destruction:.2f}"
    opponent_destruction = f"{war.opponent.destruction:.2f}"
    time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'

    e = discord.Embed(colour=data.embed_colour)
    e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)

    war_details = f'[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n' \
        f'<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: {time}'
    e.add_field(name="War Against" if war.state == 'inWar' else 'War Ended Against', value=war_details,
                inline=False)
    war_stats = f'`{war.clan.stars:>6}` <:star:854759881893740555> `{war.opponent.stars:<6}`\n' \
        f'`{war.clan.attacks_used:>6}` :crossed_swords: `{war.opponent.attacks_used:<6}`\n' \
        f'`{clan_destruction:>6}` <:destruction:782919990356606976> `{opponent_destruction:<6}`'
    e.add_field(name="War Stats", value=war_stats, inline=False)
    e.add_field(name=f'Clan Rosters\n{war.clan.name}', value=f'\u200b{data.clan_composition}', inline=False)
    e.add_field(name=war.opponent.name, value=f'\u200b{data.opponent_composition}', inline=False)
    e.set_footer(text=await data.footer_text)
    return e


async def cwl_attacks(ctx, war, war_tags):
    data = ClanWarLeagueHelper.cwl_data(ctx, war, war_tags)
    if war.state == "preparation":
        e = discord.Embed(colour=data.embed_colour)
        e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
        e.add_field(name="Preparation Day Against",
                    value=f"[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})")
        time = human_timedelta(war.start_time.time, brief=True, accuracy=2)
        e.add_field(name="War State",
                    value=f"<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: Ends in {time}",
                    inline=False)
        e.set_footer(text=await data.footer_text)
        return e

    time = f'{"Ends in" if war.state == "inWar" else "Ended"} {human_timedelta(war.end_time.time, brief=True)}'
    stars = {3: "⭐⭐⭐", 2: "⭐⭐", 1: "⭐", 0: "🔴"}
    war_attacks = []
    attacks_done = ""
    attackers_tag = []
    attacks_remaining = ""
    for attack in war.clan.members:
        war_attacks.append(attack.tag)
    for tag in war.clan.attacks:
        attackers_tag.append(tag.attacker_tag)

    for attacker in sorted(war.clan.members, key=lambda b: b.map_position, reverse=False):
        if attacker.tag in attackers_tag:
            continue
        attacks_remaining += f'{attacker.map_position:<3}{attacker.town_hall:<3}{attacker.name:<16}\n'

    for attacker in sorted(war.clan.attacks, key=lambda b: b.attacker.map_position, reverse=False):
        attacks_done += f"{attacker.attacker.map_position:<3}{attacker.attacker.town_hall:<3}" \
                        f"{attacker.attacker.name:<16}{attacker.destruction:<4}{stars[attacker.stars]}\n"

    attacks_remaining_text = 'Attack Remaining' if war.state == 'inWar' else 'Attack Missed'
    e = discord.Embed(colour=data.embed_colour)
    e.set_author(name=war.clan.name, url=war.clan.share_link, icon_url=war.clan.badge.url)
    war_details = f'[{war.opponent.name} ({war.opponent.tag})]({war.opponent.share_link})\n\n' \
                  f'<:members:782883609036062740> {data.versus}\n:hourglass_flowing_sand: {time}'
    e.add_field(name="War Against" if war.state == 'inWar' else 'War Ended Against', value=war_details, inline=False)
    e.set_footer(text=await data.footer_text)
    if len(attacks_remaining) == 0:
        e.add_field(name="<:green:770283297422835722>Attack Completed",
                    value=f'```#  TH In Game Name   %age Stars\n{attacks_done}```', inline=False)
    elif len(attacks_done) == 0:
        e.add_field(name=f"<:red:770283275246632981> {attacks_remaining_text}",
                    value=f'```#  TH  In Game Name\n{attacks_remaining}```', inline=False)
    else:
        e.add_field(name="<:green:770283297422835722>Attack Completed",
                    value=f'```#  TH In Game Name   %age Stars\n{attacks_done}```', inline=False)
        e.add_field(name=f"<:red:770283275246632981> {attacks_remaining_text}",
                    value=f'```#  TH  In Game Name\n{attacks_remaining}```', inline=False)
    return e
