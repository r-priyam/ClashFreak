import discord
from discord.ext import commands
import coc
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import th13numbers, townhall_emoji

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return f'{i + 1}'


class War_Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.coc_events.add_war_updates("#2PQUJR9RR", "#2LPUVUYLY")
        self.bot.coc_events.add_events(self.war_update)

    @staticmethod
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
                    value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**', inline=False)
        e.add_field(name='Opponent Clan',
                    value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**', inline=False)
        e.add_field(name="War Size",
                    value=f"<:members:782883609036062740> {war.team_size} vs {war.team_size}", inline=False)
        e.add_field(name="Roasters", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                    inline=False)
        return e

    @staticmethod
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
        colour = await clan_embed_colour(war.clan.level)

        e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
        e.add_field(name='Our Clan', value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**',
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
        return e

    @staticmethod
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
        colour = await clan_embed_colour(war.clan.level)
        war_clan_destruction = f"{war.clan.destruction:.2f}"
        war_oppo_destruction = f"{war.opponent.destruction:.2f}"
        e = discord.Embed(title="War Ended", colour=colour, timestamp=datetime.utcnow())
        e.add_field(name='Our Clan', value=f'**[{war.opponent.name} - {war.opponent.tag}]({war.opponent.share_link})**',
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
        return e

    @coc.WarEvents.state()
    async def war_update(self, current_state, war):
        channel_id = await self.bot.db.fetch("SELECT channel_id from clan_war_feed WHERE clan_tag=$1", war.clan.tag)
        if war.state == 'preparation':
            if war.is_cwl:
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    clan_tags.append(x.opponent.tag)
                round_check = await war_rounds(clan_tags, war.opponent.tag)
                if round_check == 1:
                    message = await War_Events.prep_message(war)
                    m = await self.bot.get_channel(channel_id).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                else:
                    message = await War_Events.prep_message(war)
                    await self.bot.get_channel(channel_id).send(embed=message)
            else:
                message = await War_Events.prep_message(war)
                m = await self.bot.get_channel(channel_id).send(embed=message)
                query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                await self.bot.db.execute(query, m.id, war.clan.tag)
        elif war.state == 'inWar':
            if war.is_cwl:
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    clan_tags.append(x.opponent.tag)
                round_check = await war_rounds(clan_tags, war.opponent.tag)
                if round_check == 1:
                    message = await War_Events.battle_message(war)
                    m = await self.bot.get_channel(channel_id).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                else:
                    message = await War_Events.battle_message(war)
                    await self.bot.get_channel(channel_id).send(embed=message)
            else:
                message = await War_Events.battle_message(war)
                m = await self.bot.get_channel(channel_id).send(embed=message)
                query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                await self.bot.db.execute(query, m.id, war.clan.tag)
        else:
            if war.is_cwl:
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    clan_tags.append(x.opponent.tag)
                round_check = await war_rounds(clan_tags, war.opponent.tag)
                if round_check == 1:
                    message = await War_Events.end_message(war)
                    m = await self.bot.get_channel(channel_id).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                else:
                    message = await War_Events.end_message(war)
                    await self.bot.get_channel(channel_id).send(embed=message)
            else:
                message = await War_Events.end_message(war)
                await self.bot.get_channel(channel_id).send(embed=message)
                query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                await self.bot.db.execute(query, None, war.clan.tag)


def setup(bot):
    bot.add_cog(War_Events(bot))
