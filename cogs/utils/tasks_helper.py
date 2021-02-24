import coc
import discord
from datetime import datetime
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import town_hall_emojis, blue_numbers, labels, cwl_badge

clan_type_emojis = {"open": "<:open:787927605109325824>",
                    "inviteOnly": "<:inviteonly:787927653944524822>",
                    "closed": "<:close:787927741558816798>"
                    }

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def embed_update(clan, message):
    if message is None:
        response = {}
        players = await clan.get_detailed_members().flatten()
        for member in sorted(players, key=lambda p: p.town_hall, reverse=True):
            th = member.town_hall
            if th not in response:
                response[th] = 0
            response[th] += 1
        comp = ""
        for i in response:
            a = response[i]
            emoji = town_hall_emojis[i]
            emoji_number = blue_numbers[a]
            comp += f" {emoji} {emoji_number}"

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
                              f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}**Composition**\n{comp[:]}"
                              f"", inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text='Last Updated', icon_url=url)
        return embed
    else:
        response = {}
        async for member in clan.get_detailed_members():
            th = member.town_hall
            if th not in response:
                response[th] = 0
            response[th] += 1
        comp = ""
        for i in response:
            a = response[i]
            emoji = town_hall_emojis[i]
            emoji_number = blue_numbers[a]
            comp += f" {emoji} {emoji_number}"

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
                              f"**Clan War League**\n{b} {clan.war_league.name}\n**Labels**\n{lab}**Composition**\n{comp[:]}"
                              f"", inline=False)
        embed.set_thumbnail(url=clan.badge.small)
        embed.set_footer(text='Last Updated', icon_url=url)
        return embed


async def donation_board(clan):
    if clan.member_count <= 30:
        embeds = []
        max_embed = 32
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