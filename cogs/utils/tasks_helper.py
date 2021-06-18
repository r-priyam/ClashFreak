from datetime import datetime

import coc
import discord

from cogs.utils import emojis
from cogs.utils.colours import clan_embed_colour

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def embed_update(clan, requirements):
    clan_compo, clan_compo_send, emoji = {}, '', ''
    players = await clan.get_detailed_members().flatten()
    for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
        if member.town_hall not in clan_compo:
            clan_compo[member.town_hall] = 0
        clan_compo[member.town_hall] += 1
    line_break = 0
    emojis_config = {9: emojis.black_numbers, 10: emojis.red_numbers, 11: emojis.yellow_numbers,
                     12: emojis.sky_blue_numbers, 13: emojis.blue_numbers, 14: emojis.light_green_emojis}
    for town_hall, value in clan_compo.items():
        emoji = emojis_config.get(town_hall, emojis.peach_numbers)
        line_break += 1
        clan_compo_send += f'{emojis.town_hall_emojis[town_hall]} {emoji[value]} '
        if line_break == 5:
            line_break = 0
            clan_compo_send += '\n'

    clan_type = ''
    if clan.type == 'inviteOnly':
        clan_type = 'Invite Only'
    elif clan.type == 'open':
        clan_type = 'Open'
    elif clan.type == 'closed':
        clan_type = 'Closed'

    colour = await clan_embed_colour(clan.level)

    embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    embed.title = f'{clan.name}({clan.tag})'
    embed.url = clan.share_link
    if clan.description:
        embed.add_field(name='__Description__', value=clan.description, inline=False)
    embed.add_field(name='__General__',
                    value=f'**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n'
                          f'**Clan Type**\n{emojis.clan_type_emojis[clan.type]} {clan_type}\n**Clan Location**\n'
                          f'{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682> {clan.points} '
                          f'<:bbt:783285680750723092> {clan.versus_points}\n**Required Trophies**\n'
                          f'<:hbt:783285740049006682> {clan.required_trophies}\n**Clan War League**\n'
                          f'{emojis.cwl_badge[clan.war_league.name]} {clan.war_league.name}',
                    inline=False)
    if clan.labels:
        _labels = ''
        for label in clan.labels:
            _labels += f'{emojis.labels[label.name]} {label.name}\n'
        embed.add_field(name='__Clan Labels__', value=_labels, inline=False)
    if requirements:
        embed.add_field(name='__Clan Requirements__', value=requirements, inline=False)
    embed.add_field(name='__Clan Composition__', value=f'\u200b{clan_compo_send}', inline=False)
    embed.set_thumbnail(url=clan.badge.small)
    embed.set_footer(text='Last Updated', icon_url=url)
    return embed


async def donation_board(self, clan):
    if clan.member_count <= 30:
        embeds = []
        max_embed = 32
        e = discord.Embed(title='',
                          description='`#  Don.   Rec.     Name          `\n')
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        for idx, player in enumerate(players):
            query = """SELECT player_tag, SUM(donations) AS 'don', SUM(receives) AS 'rec' FROM donation_records
                            WHERE clan_tag = $1 GROUP BY player_tag"""
            fetch = await self.bot.db.fetch(query, clan.tag)

            saved_donations = {n['player_tag']: {'don': n['don'], 'rec': n['rec']} for n in fetch}
            data = saved_donations.get(player.tag)
            name = player.name
            donation = data['don'] + player.donations if data is not None else player.donations
            receive = data['rec'] + player.received if data is not None else player.received
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title='',
                                  description='`#  Don.   Rec.     Name          `\n')
                embeds.append(e)
            e.description += f'`{idx + 1:<3}{donation:<7}{receive:<7}{name:<16}`\n'
            e.colour = colour
            e.timestamp = datetime.utcnow()
            e.set_author(name=f'{clan.name} - {clan.tag}', url=clan.share_link, icon_url=clan.badge.url)
            e.set_footer(
                text=f'Page: 1 [{datetime.utcnow().strftime("%B")} {datetime.utcnow().strftime("%Y")}]',
                icon_url=url)
        return embeds
    else:
        embeds = []
        max_embed = 27
        e = discord.Embed(title='',
                          description='`#  Don.   Rec.     Name          `\n')
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        for idx, player in enumerate(players):
            query = """SELECT player_tag, SUM(donations) AS 'don', SUM(receives) AS 'rec' FROM donation_records
                    WHERE clan_tag = $1 GROUP BY player_tag"""
            fetch = await self.bot.db.fetch(query, clan.tag)

            saved_donations = {n['player_tag']: {'don': n['don'], 'rec': n['rec']} for n in fetch}
            data = saved_donations.get(player.tag)
            name = player.name
            donation = data['don'] + player.donations if data is not None else player.donations
            receive = data['rec'] + player.received if data is not None else player.received
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title='',
                                  description='`#  Don.   Rec.     Name          `\n')
                embeds.append(e)
            e.description += f'`{idx + 1:<3}{donation:<7}{receive:<7}{name:<16}`\n'
            e.colour = colour
            e.timestamp = datetime.utcnow()
            e.set_author(name=f'{clan.name} - {clan.tag}', url=clan.share_link, icon_url=clan.badge.url)
            e.set_footer(
                text=f'Page: {embeds.index(e) + 1} [{datetime.utcnow().strftime("%B")} '
                     f'{datetime.utcnow().strftime("%Y")}]',
                icon_url=url)
        return embeds


async def super_troops_board(clan):
    colour = await clan_embed_colour(clan.level)
    super_barbarian, super_archer, super_giant, super_goblin, super_wall_breaker, super_wizard = '', '', '', '', '', ''
    inferno_dragon, super_minion, super_valkyrie, super_witch, ice_hound, rocket_balloon = '', '', '', '', '', ''

    super_troops = {'Super Barbarian': {'name': '<:superbarb:833578104828067860> Super Barbarian',
                                        'value': super_barbarian},
                    'Super Archer': {'name': '<:superarch:833578104689393715> Super Archer', 'value': super_archer},
                    'Super Giant': {'name': '<:supergiant:833578104865292308> Super Giant', 'value': super_giant},
                    'Sneaky Goblin': {'name': '<:supergob:833578104706170881> Sneaky Goblin', 'value': super_goblin},
                    'Super Wall Breaker': {'name': '<:superwb:833578104651120680> Super Wall Breaker',
                                           'value': super_wall_breaker},
                    'Super Wizard': {'name': '<:superwizard:833578104798576660> Super Wizard', 'value': super_wizard},
                    'Inferno Dragon': {'name': '<:superinferno:833578104458838037> Inferno Dragon',
                                       'value': inferno_dragon},
                    'Super Minion': {'name': '<:superminion:833578104789663784> Super Minion', 'value': super_minion},
                    'Super Valkyrie': {'name': '<:supervalk:833578104785600512> Super Valkyrie',
                                       'value': super_valkyrie},
                    'Super Witch': {'name': '<:superwitch:833578104344805397> Super Witch', 'value': super_witch},
                    'Ice Hound': {'name': '<:superice:833578104399593492> Ice Hound', 'value': ice_hound},
                    'Rocket Balloon': {'name': '<:rocketbslloon:855442320768892948> Rocket Balloon',
                                       'value': rocket_balloon}}
    async for member in clan.get_detailed_members():
        for troop in member.troops:
            if troop.is_active:
                super_troops[troop.name]['value'] += f'{member.name}\n'

    embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    embed.set_author(name=clan.name, icon_url=clan.badge.url)
    embed.set_footer(text='Last Updated')
    for data in super_troops.values():
        if len(data['value']) == 0:
            continue
        embed.add_field(name=data['name'], value=f'```\n{data["value"]}```', inline=False)
    return embed
