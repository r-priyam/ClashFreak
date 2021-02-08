import coc
import discord
import pytz
from datetime import datetime
from cogs.utils.emojis import townhall_emoji, th13numbers
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta
from discord.ext import commands, tasks

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'
IST = pytz.timezone('Asia/Kolkata')


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class cwl_war_events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cwl_tags.start()
        self.cwl_board_update.start()
        self.bot.scheduler.add_job(self.check_cwl_war,
                                   CronTrigger(day="01, 02, 03", minute='0, 30', second='00', timezone=IST))

    @tasks.loop(seconds=10)
    async def cwl_tags(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch("SELECT clan_tag from clan_war_feed WHERE cwl IS True and channel_id IS NOT NULL")
        self.bot.coc_war.add_war_updates(*[n[0] for n in query])

    async def check_cwl_war(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id from clan_war_feed WHERE channel_id IS NOT NULL AND cwl IS False")
        for x in [n[0] for n in query]:
            war = await self.bot.coc_war.get_current_war(x)
            if not war:
                war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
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
                e.set_footer(text=f"Round #1", icon_url=url)
                m = await self.bot.get_channel(*[n[1] for n in query]).send(embed=e)
                query_update = "UPDATE clan_war_feed SET cwl=$1, message_1=$2 WHERE clan_tag=$3"
                await self.bot.db.execute(query_update, True, m.id, x)

    @staticmethod
    async def prep_message(war, round):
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
        return e

    @staticmethod
    async def war_message(war, round):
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
        return e

    @staticmethod
    async def war_end_message(war, round):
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
        return e

    @coc.WarEvents.state()
    async def cwl_war_update(self, current_war, war):
        if war.is_cwl:
            to_fetch = await self.bot.db.fetch("SELECT channel_id from clan_war_feed WHERE clan_tag=$1", war.clan.tag)
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for x in self.bot.coc_war.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                clan_tags.append(x.opponent.tag)
            round = await war_rounds(clan_tags, war.opponent.tag)
            if war.state == 'preparation':
                if round == 2:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_2=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif round == 3:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_3=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif round == 4:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_4=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif round == 5:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_5=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif round == 6:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_6=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif round == 7:
                    message = await cwl_war_events.prep_message(war, round)
                    m = await self.bot.get_channel(*[n[0] for n in to_fetch]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_7=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
            elif war.state == 'warEnded':
                if round == 1:
                    query = "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 2:
                    query = "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 3:
                    query = "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 4:
                    query = "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 5:
                    query = "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 6:
                    query = "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                else:
                    query = "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    m = await cwl_war_events.war_end_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                    to_up = "UPDATE clan_war_feed SET cwl=$1 WHERE clan_tag=$2"
                    await self.bot.db.execute(to_up, False, war.clan.tag)

    @tasks.loop(minutes=30)
    async def cwl_board_update(self):
        query = "SELECT clan_tag from clan_war_feed WHERE cwl IS True"
        for x in [n[0] for n in query]:
            try:
                war = await self.bot.coc_war.get_current_war(x)
            except coc.PrivateWarLog:
                return
            if war is None:
                a = coc.WarRound.current_preparation
            else:
                a = coc.WarRound.current_war
            war = await self.bot.coc.get_current_war(x, cwl_round=a)
            if not war.is_cwl:
                pass
            else:
                if len(war.league_group.rounds) == 7:
                    war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
            tags_list = [item for elem in war.league_group.rounds for item in elem]
            clan_tags = []
            async for y in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=x):
                clan_tags.append(y.opponent.tag)
            if war.state == 'inWar':
                round = await war_rounds(clan_tags, war.opponent.tag)
                if round == 1:
                    query = "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 2:
                    query = "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 3:
                    query = "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 4:
                    query = "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 5:
                    query = "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                elif round == 6:
                    query = "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)
                else:
                    query = "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", x
                    m = await cwl_war_events.war_message(war, round)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=m)


def setup(bot):
    bot.add_cog(cwl_war_events(bot))