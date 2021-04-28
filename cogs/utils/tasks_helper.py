from datetime import datetime

import coc
import discord

from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import town_hall_emojis, blue_numbers, labels, cwl_badge, red_numbers, peach_numbers, \
    yellow_numbers, \
    black_numbers, sky_blue_numbers, light_green_emojis

clan_type_emojis = {"open": "<:open:787927605109325824>",
                    "inviteOnly": "<:inviteonly:787927653944524822>",
                    "closed": "<:close:787927741558816798>"
                    }

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def embed_update(clan, message):
    if message is None:
        clan_compo, clan_compo_send, emoji = {}, '', ''
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            if member.town_hall not in clan_compo:
                clan_compo[member.town_hall] = 0
            clan_compo[member.town_hall] += 1
        line_break = 0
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
            line_break += 1
            clan_compo_send += f"{town_hall_emojis[x]} {emoji[y]} "
            if line_break == 5:
                line_break = 0
                clan_compo_send += f"\n"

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
            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\n**Description**\n{clan.description}",
            colour=colour, timestamp=datetime.utcnow())
        embed.add_field(name="__**General**__",
                        value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                              f"**Clan Type**\n{clan_type_emojis[clan.type]} {two}\n**Clan Location**\n{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points}"
                              f" <:bbt:783285680750723092>{clan.versus_points}\n**Required Trophies**\n<:hbt:783285740049006682> {clan.required_trophies}\n"
                              f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}"
                              f"", inline=False)
        embed.add_field(name="Clan Composition", value=f'\u200b {clan_compo_send}', inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text='Last Updated', icon_url=url)
        return embed
    else:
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
            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\n**Description**\n{clan.description}",
            colour=colour, timestamp=datetime.utcnow())
        embed.add_field(name="__**General**__",
                        value=f"**Leader**\n<:crown:783289641133801472>{clan.get_member_by(role=coc.Role.leader)}\n"
                              f"**Clan Type**\n{clan_type_emojis[clan.type]} {two}\n**Clan Location**\n{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points}"
                              f" <:bbt:783285680750723092>{clan.versus_points}\n**Required Trophies**\n<:hbt:783285740049006682> {clan.required_trophies}\n"
                              f"**Clan Requirements**\n{message}\n"
                              f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}", inline=False)
        embed.add_field(name="Clan Composition", value=clan_compo_send, inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text='Last Updated', icon_url=url)
        return embed


async def donation_board(self, clan):
    if clan.member_count <= 30:
        embeds = []
        max_embed = 32
        e = discord.Embed(title="",
                          description=f"`#  Don.   Rec.     Name          `\n")
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        for idx, player in enumerate(sorted(players, key=lambda p: p.donations, reverse=True)):
            query = "SELECT donations, receives FROM donation_records WHERE player_tag = $1 and clan_tag = $2"
            fetch = await self.bot.db.fetch(query, player.tag, clan.tag)
            if fetch:
                name = player.name
                donation = player.donations + sum([n[0] for n in fetch])
                receive = player.received + sum([n[1] for n in fetch])
            else:
                name = player.name
                donation = player.donations
                receive = player.received
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title="",
                                  description=f"`#  Don.   Rec.     Name          `\n")
                embeds.append(e)
            e.description += f'`{idx + 1:<3}{donation:<7}{receive:<7}{name:<16}`\n'
            e.colour = colour
            e.timestamp = datetime.utcnow()
            e.set_author(name=f"{clan.name} - {clan.tag}", url=clan.share_link, icon_url=clan.badge.url)
            if clan.member_count <= 30:
                e.set_footer(text=f'Page - {embeds.index(e) + 1} [{datetime.utcnow().strftime("%B")} {datetime.utcnow().strftime("%Y")}]', icon_url=url)
            else:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}/2 [{datetime.utcnow().strftime("%B")} {datetime.utcnow().strftime("%Y")}]', icon_url=url)
        return embeds
    else:
        embeds = []
        max_embed = 27
        e = discord.Embed(title="",
                          description=f"`#  Don.   Rec.     Name          `\n")
        embeds.append(e)
        colour = await clan_embed_colour(clan.level)
        players = await clan.get_detailed_members().flatten()
        for idx, player in enumerate(sorted(players, key=lambda p: p.donations, reverse=True)):
            name = player.name
            donation = player.donations
            receive = player.received
            if len(e.description.splitlines()) >= max_embed:
                e = discord.Embed(title="",
                                  description=f"`#  Don.   Rec.     Name          `\n")
                embeds.append(e)
            e.description += f'`{idx + 1:<3}{donation:<7}{receive:<7}{name:<16}`\n'
            e.colour = colour
            e.timestamp = datetime.utcnow()
            e.set_author(name=f"{clan.name} - {clan.tag}", url=clan.share_link, icon_url=clan.badge.url)
            if clan.member_count <= 30:
                e.set_footer(text=f'Page - {embeds.index(e) + 1} [{datetime.utcnow().strftime("%B")} {datetime.utcnow().strftime("%Y")}]', icon_url=url)
            else:
                e.set_footer(text=f'Page - {embeds.index(e) + 1}/2 [{datetime.utcnow().strftime("%B")} {datetime.utcnow().strftime("%Y")}]', icon_url=url)
        return embeds


async def super_troops_board(clan):
    colour = await clan_embed_colour(clan.level)
    super_barbarian = ""
    super_archer = ""
    super_giant = ""
    super_goblin = ""
    super_wall_breaker = ""
    super_wizard = ""
    inferno_dragon = ""
    super_minion = ""
    super_valkyrie = ""
    super_witch = ""
    ice_hound = ""
    async for member in clan.get_detailed_members():
        for troop in member.troops:
            if troop.is_active:
                if troop.name == "Super Archer":
                    super_archer += f"{member.name}\n"
                if troop.name == "Super Barbarian":
                    super_barbarian += f"{member.name}\n"
                if troop.name == "Super Giant":
                    super_giant += f"{member.name}\n"
                if troop.name == "Sneaky Goblin":
                    super_goblin += f"{member.name}\n"
                if troop.name == "Ice Hound":
                    ice_hound += f"{member.name}\n"
                if troop.name == "Inferno Dragon":
                    inferno_dragon += f"{member.name}\n"
                if troop.name == "Super Minion":
                    super_minion += f"{member.name}\n"
                if troop.name == "Super Valkyrie":
                    super_valkyrie += f"{member.name}\n"
                if troop.name == "Super Wall Breaker":
                    super_wall_breaker += f"{member.name}\n"
                if troop.name == "Super Witch":
                    super_witch += f"{member.name}\n"
                if troop.name == "Super Wizard":
                    super_wizard += f"{member.name}\n"
    fields = [("<:superbarb:833578104828067860> Super Barbarian", super_barbarian, False),
              ("<:superarch:833578104689393715> Super Archer", super_archer, False),
              ("<:supergiant:833578104865292308> Super Giant", super_giant, False),
              ("<:supergob:833578104706170881> Sneaky Goblin", super_goblin, False),
              ("<:superwb:833578104651120680> Super Wall Breaker", super_wall_breaker, False),
              ("<:superwizard:833578104798576660> Super Wizard", super_wizard, False),
              ("<:superinferno:833578104458838037> Inferno Dragon", inferno_dragon, False),
              ("<:superminion:833578104789663784> Super Minion", super_minion, False),
              ("<:supervalk:833578104785600512> Super Valkyrie", super_valkyrie, False),
              ("<:superwitch:833578104344805397> Super Witch", super_witch, False),
              ("<:superwizard:833578104798576660> Ice Hound", ice_hound, False)]

    embed = discord.Embed(colour=colour, timestamp=datetime.utcnow())
    embed.set_author(name=clan.name, icon_url=clan.badge.url)
    embed.set_footer(text="Last Updated")
    for name, value, inline in fields:
        if len(value) == 0:
            continue
        embed.add_field(name=name, value=f"```\n{value}```", inline=inline)
    return embed
