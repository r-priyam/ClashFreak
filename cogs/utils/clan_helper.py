import coc
import discord
from time import time
from datetime import datetime
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import league, town_hall_emojis, blue_numbers, labels, cwl_badge, peach_numbers, black_numbers, \
    sky_blue_numbers, yellow_numbers, red_numbers, light_green_emojis


url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'

clan_type_emojis = {"open": "<:open:787927605109325824>",
                    "inviteOnly": "<:inviteonly:787927653944524822>",
                    "closed": "<:close:787927741558816798>"
                    }


async def clan_composition(ctx, clan):
    embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=0xff3333)
    message = await ctx.send(embed=embed)
    start = time()
    clan_compo, clan_compo_send, emoji = {}, '', ''
    players = await clan.get_detailed_members().flatten()
    for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
        if member.town_hall not in clan_compo:
            clan_compo[member.town_hall] = 0
        clan_compo[member.town_hall] += 1
    for x, y in clan_compo.items():
        if x in [1, 2, 3, 4, 5, 6, 7, 8]:
            emoji = peach_numbers
        if x == 9:
            emoji = black_numbers
        if x == 10:
            emoji = red_numbers
        if x == 11:
            emoji = yellow_numbers
        if x == 12:
            emoji = sky_blue_numbers
        if x == 13:
            emoji = blue_numbers
        if x == 14:
            emoji = light_green_emojis
        clan_compo_send += f"{town_hall_emojis[x]} {emoji[y]} \n"
    end = time()
    try:
        e = discord.Embed(description=f"[{clan.name} - {clan.tag}]({clan.share_link})\n{clan_compo_send}\n"
                                      f"<:members:782927495241662504> {blue_numbers[clan.member_count]} `OF` <:50:813801189258035210>",
                          )
        e.set_thumbnail(url=clan.badge.small)
        e.set_footer(text=f"Fetched in {(end-start)*1000:.2f} ms", icon_url=url)
    except KeyError:
        e = discord.Embed(description=f"[{clan.name} - {clan.tag}]({clan.share_link})\n\n**Clan is having 0 Clan Members**")
    await message.edit(embed=e)


async def players_command(clan):
    embeds = []
    max_embed = 26
    e = discord.Embed(title="", description=f"<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
    embeds.append(e)
    colour = await clan_embed_colour(clan.level)
    async for player in clan.get_detailed_members():
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description="<:trophy:776154919114768395> `TH XP  In Game Name       TAG     `\n")
            embeds.append(e)
        e.description += f'{league[player.league.name]:<} `{player.town_hall:<2} {player.exp_level:<3} {player.name:<15} {player.tag:<11}`\n'
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        e.colour = colour
        if clan.member_count <= 25:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=url)
        else:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def heroes_command(clan):
    colour = await clan_embed_colour(clan.level)
    embeds = []
    max_embed = 28
    e = discord.Embed(title="",
                      description=f"`BK AQ GW RC  TH      Name        `\n")
    embeds.append(e)
    async for player in clan.get_detailed_members():
        bk = player.get_hero("Barbarian King")
        if bk is None:
            bkl = "-"
        else:
            bkl = bk.level
        aq = player.get_hero("Archer Queen")
        if aq is None:
            aql = "-"
        else:
            aql = aq.level
        gw = player.get_hero("Grand Warden")
        if gw is None:
            gwl = "-"
        else:
            gwl = gw.level
        rc = player.get_hero("Royal Champion")
        if rc is None:
            rcl = "-"
        else:
            rcl = rc.level
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"`BK AQ GW RC  TH      Name        `\n")
            embeds.append(e)
        e.description += f'`{bkl:<3}{aql:<3}{gwl:<3}{rcl:<4}{player.town_hall:<3}{player.name:<17}`\n'
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        e.colour = colour
        if clan.member_count <= 25:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=url)
        else:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def donation_command(clan):
    colour = await clan_embed_colour(clan.level)
    embeds = []
    max_embed = 27
    e = discord.Embed(title="",
                      description=f"`Don. Rec.    Tag         Name         `\n")
    embeds.append(e)
    async for player in clan.get_detailed_members():
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"`Don. Rec.    Tag         Name         `\n")
            embeds.append(e)
        e.description += f'`{player.donations:<5}{player.received:<5}{player.tag:<12}{player.name:<16}`\n'
        e.colour = colour
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        e.timestamp = datetime.utcnow()
        if clan.member_count <= 25:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=url)
        else:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def donation_ascending(clan):
    colour = await clan_embed_colour(clan.level)
    embeds = []
    max_embed = 27
    e = discord.Embed(title="",
                      description=f"`Don. Rec.    Tag         Name         `\n")
    embeds.append(e)
    players = await clan.get_detailed_members().flatten()
    for player in sorted(players, key=lambda p: p.donations, reverse=False):
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"`Don. Rec.    Tag         Name         `\n")
            embeds.append(e)
        e.description += f'`{player.donations:<5}{player.received:<5}{player.tag:<12}{player.name:<16}`\n'
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        e.colour = colour
        e.timestamp = datetime.utcnow()
        if clan.member_count <= 25:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=url)
        else:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def donation_descending(clan):
    colour = await clan_embed_colour(clan.level)
    embeds = []
    max_embed = 27
    e = discord.Embed(title="",
                      description=f"`Don. Rec.    Tag         Name         `\n")
    embeds.append(e)
    players = await clan.get_detailed_members().flatten()
    for player in sorted(players, key=lambda p: p.donations, reverse=True):
        name = player.name
        tag = player.tag
        donation = player.donations
        receive = player.received
        if len(e.description.splitlines()) >= max_embed:
            e = discord.Embed(title="",
                              description=f"`Don. Rec.    Tag         Name         `\n")
            embeds.append(e)
        e.description += f'`{donation:<5}{receive:<5}{tag:<12}{name:<16}`\n'
        e.colour = colour
        e.set_author(name=clan.name, icon_url=clan.badge.url, url=clan.share_link)
        e.timestamp = datetime.utcnow()
        if clan.member_count <= 25:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}', icon_url=url)
        else:
            e.set_footer(text=f'Page - {embeds.index(e) + 1}/2', icon_url=url)
    return embeds


async def clan_command(clan):
    clan_compo, clan_compo_send, emoji = {}, '', ''
    players = await clan.get_detailed_members().flatten()
    for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
        if member.town_hall not in clan_compo:
            clan_compo[member.town_hall] = 0
        clan_compo[member.town_hall] += 1
    for x, y in clan_compo.items():
        if x in [1, 2, 3, 4, 5, 6, 7, 8]:
            emoji = peach_numbers
        if x == 9:
            emoji = black_numbers
        if x == 10:
            emoji = red_numbers
        if x == 11:
            emoji = yellow_numbers
        if x == 12:
            emoji = sky_blue_numbers
        if x == 13:
            emoji = blue_numbers
        if x == 14:
            emoji = light_green_emojis
        clan_compo_send += f"{town_hall_emojis[x]} {emoji[y]}"

    two = ""
    if clan.type == "inviteOnly":
        two = "Invite Only"
    elif clan.type == "open":
        two = "Open"
    elif clan.type == "closed":
        two = "Closed"

    lab = ""
    a = [label.name for label in clan.labels]
    for b in a:
        lab += f"{labels[b]} {b}\n"

    a = clan.war_league.name
    b = cwl_badge[a]

    colour = await clan_embed_colour(clan.level)

    embed = discord.Embed(
        description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\n{clan.description}",
        colour=colour)
    embed.add_field(name="**General**",
                    value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                          f"**Clan Type**\n{clan_type_emojis[clan.type]} {two}\n**Clan Location**\n{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points}"
                          f" <:bbt:783285680750723092>{clan.versus_points}\n**Required Trophies**\n<:hbt:783285740049006682> {clan.required_trophies}\n"
                          f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}**Composition**\n{clan_compo_send}", inline=False)
    embed.set_thumbnail(url=clan.badge.small)
    embed.set_footer(text=f"Total Members = {clan.member_count}/50", icon_url=url)
    return embed