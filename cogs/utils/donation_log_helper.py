import itertools

import discord

from collections import namedtuple
from datetime import datetime

from cogs.utils.emojis import green_numbers, red_numbers

SlimDonationEvent = namedtuple('SlimDonationEvent', 'donations received name clan_tag log_config')
SlimDonationEvent2 = namedtuple("SlimDonationEvent", "donations received name tag clan_tag clan_name log_config")
SlimTrophyEvent = namedtuple('SlimTrophyEvent', 'trophies league_id name clan_tag clan_name log_config')


def get_line_chunks(lines, max_size=1950):
    if not lines:
        return

    chars = 0
    idx_start = 0
    for idx, line in enumerate(lines):
        chars += len(line) + 1
        if chars > max_size:
            yield lines[idx_start:idx]
            chars = len(line) + 1
            idx_start = idx
        if idx == len(lines) - 1:
            yield lines[idx_start:]


# def format_donation_log_message(player):
#     if player.donations:
#         emoji2 = 'online'
#         if player.donations <= 50:
#             number = blue_numbers[player.donations]
#         else:
#             number = str(player.donations)
#     else:
#         emoji2 = 'offline'
#         if 0 < player.received <= 50:
#             number = blue_numbers[player.received]
#         else:
#             number = str(player.received)
#     return f'{emoji2} {number} {player.name} ({player.clan_name})'


def format_donation_log_message_test(player):
    if player.donations:
        emoji2 = '<:don:822863655267074068>'
        if player.donations <= 100:
            number = green_numbers[player.donations]
        else:
            number = str(player.donations)
    else:
        emoji2 = '<:rec:783289641515089951>'
        if 0 < player.received <= 100:
            number = red_numbers[player.received]
        else:
            number = str(player.received)
    return f'{emoji2} {number} {player.name}'


def get_received_combos(clan_events):
    valid_events = [n for n in clan_events if n.received]
    combos = {}
    for n in valid_events:
        for x in valid_events:
            if n == x:
                continue
            combos[n.received + x.received] = (n, x)

            for y in valid_events:
                if y == x or y == n:
                    continue

                combos[x.received + n.received + y.received] = (n, x, y)

    return combos


async def get_matches_for_detailed_log(clan_events):
    responses = {
        "exact": [],
        "combo": [],
        "unknown": []
    }

    donation_matches = [x for x in clan_events if
                        x.donations and x.donations in set(n.received for n in clan_events if n.tag != x.tag)]

    for match in donation_matches:
        corresponding_received = [x for x in clan_events if x.received == match.donations and x.tag != match.tag]

        if not corresponding_received:
            continue
        if len(corresponding_received) > 1:
            continue
        if match not in clan_events:
            continue
        if corresponding_received[0] not in clan_events:
            continue

        responses["exact"].append(format_donation_log_message_test(match))
        clan_events.remove(match)

        responses["exact"].append(format_donation_log_message_test(corresponding_received[0]))
        clan_events.remove(corresponding_received[0])

    possible_received_combos = get_received_combos(clan_events)

    matches = [n for n in clan_events if n.donations in possible_received_combos.keys()]

    for event in matches:
        received_combos = possible_received_combos.get(event.donations)
        if not all(x in clan_events for x in received_combos):
            continue

        if not received_combos:
            continue

        for x in (event, *received_combos):
            responses["combo"].append(format_donation_log_message_test(x))
            clan_events.remove(x)

    for event in clan_events:
        responses["unknown"].append(format_donation_log_message_test(event))
        clan_events.remove(event)

    return responses


def get_events_fmt(events):
    messages = []

    if any(n for n in events["exact"]):
        messages.append("<:donated:787717758762745916> **Donated | Received** <:received:787717758959091763>")
        messages.extend(events["exact"])
    if any(n for n in events["combo"]):
        messages.append("\n<:donated:787717758762745916> **Multiple Donations | Receives** <:received:787717758959091763>")
        messages.extend(events["combo"])
    if any(n for n in events["unknown"]):
        messages.append("\n<:donated:787717758762745916> **Unknown** <:received:787717758959091763>")
        messages.extend(events["unknown"])
    return messages


async def get_detailed_log(coc_client, all_clan_events, raw_events: bool = False):
    embeds = []
    for (tag, clan_events) in itertools.groupby(all_clan_events, key=lambda x: x.clan_tag):
        events = await get_matches_for_detailed_log(list(clan_events))
        if raw_events:
            embeds.append((tag, events))
            continue

        clan = await coc_client.get_clan(tag)
        messages = get_events_fmt(events)
        for lines in get_line_chunks(messages):
            e = discord.Embed(
                colour=0x607d8b,
                description="\n".join(lines)
            )
            e.title = f"{clan.name} ({clan.tag})"
            e.url = clan.share_link
            e.set_thumbnail(url=clan.badge.small)
            e.set_footer(text="Reported").timestamp = datetime.utcnow()
            embeds.append(e)
    return embeds


# async def get_basic_log(events):
#     messages = []
#     for x in events:
#         messages.append(format_donation_log_message(x))
#
#     group_batch = []
#     for i in range(math.ceil(len(messages) / 20)):
#         group_batch.append(messages[i * 20:(i + 1) * 20])
#
#     return group_batch