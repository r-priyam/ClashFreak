import asyncio

import coc
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

from cogs.utils.war_events_helper import war_message, cwl_prep_message, cwl_end_message, cwl_war_message

IST = pytz.timezone('Asia/Kolkata')
url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class War_Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.add_war_event.start()
        self.war_message_update.start()
        self.bot.coc_war.add_events(self.war_update)
        self.bot.scheduler.add_job(self.load_cwl_checker, CronTrigger(day='01', hour='13', minute='30', timezone=IST))
        self.bot.scheduler.add_job(self.unload_cwl_checker, CronTrigger(day='04', hour='13', minute='30', timezone=IST))
        self.bot.scheduler.add_job(self.cwl_last_war_update, CronTrigger(day='06, 07, 08, 09, 10, 11, 12, 13', minute='30', timezone=IST))

    def cog_unload(self):
        self.bot.coc_war.remove_events(self.war_update)
        self.add_war_event.cancel()
        self.war_message_update.cancel()

    async def load_cwl_checker(self):
        self.bot.load_extension("cogs.cwl-war_events")
        print('Loaded Cog file to check CWL War')

    async def unload_cwl_checker(self):
        self.bot.unload_extension("cogs.cwl-war_events")
        print('Unloaded Cog file to check CWL War')

    @tasks.loop(seconds=10)
    async def add_war_event(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL")
        self.bot.coc_war.add_war_updates(*[n[0] for n in query])

    @coc.WarEvents.state()
    async def war_update(self, current_state, war):
        if war.state == 'preparation':
            if war is None:
                pass
            if war.is_cwl:
                to_fetch = await self.bot.db.fetch("SELECT channel_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc_events_imp.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    try:
                        clan_tags.append(x.opponent.tag)
                    except AttributeError:
                        clan_tags.append(x.opponent.tag)
                cwl_round = await war_rounds(clan_tags, war.opponent.tag)
                await asyncio.sleep(2)
                if cwl_round == 2:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_2=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif cwl_round == 3:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_3=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif cwl_round == 4:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_4=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif cwl_round == 5:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_5=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif cwl_round == 6:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_6=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
                elif cwl_round == 7:
                    message = await cwl_prep_message(war, cwl_round)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_7=$1 WHERE clan_tag=$2'
                    await self.bot.db.execute(query, m.id, war.clan.tag)
            if not war.is_cwl:
                to_fetch = await self.bot.db.fetch("SELECT channel_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                message = await war_message(war)
                await asyncio.sleep(2)
                m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                query = 'UPDATE clan_war_feed SET message_id=$1 WHERE clan_tag=$2'
                await self.bot.db.execute(query, m.id, war.clan.tag)
        elif war.state == 'inWar':
            if war is None:
                pass
            if war.is_cwl:
                await asyncio.sleep(2)
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc_events_imp.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    clan_tags.append(x.opponent.tag)
                cwl_round = await war_rounds(clan_tags, war.opponent.tag)
                if cwl_round == 1:
                    query = "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_1=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 2:
                    query = "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_2=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 3:
                    query = "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_3=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 4:
                    query = "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_4=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 5:
                    query = "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_5=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 6:
                    query = "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_6=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                else:
                    query = "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_war_message(war, cwl_round)
                        message = await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                        to_update = "UPDATE clan_war_feed SET message_7=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, message.id, war.clan.tag)
                    else:
                        m = await cwl_war_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                    to_up = "UPDATE clan_war_feed SET cwl=$1 WHERE clan_tag=$2"
                    await self.bot.db.execute(to_up, False, war.clan.tag)
            else:
                to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                if None in [n[1] for n in to_fetch]:
                    message = await war_message(war)
                    await asyncio.sleep(2)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_id=$1, update=$2 WHERE clan_tag=$3'
                    await self.bot.db.execute(query, m.id, True, war.clan.tag)
                    self.bot.war_tags.append(war.clan.tag)
                else:
                    to_up = "UPDATE clan_war_feed SET update=$1 WHERE clan_tag=$2"
                    await self.bot.db.execute(to_up, True, war.clan.tag)
                    m = await war_message(war)
                    await asyncio.sleep(2)
                    channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                    message = await channel.fetch_message([n[1] for n in to_fetch][0])
                    await message.edit(embed=m)
                    self.bot.war_tags.append(war.clan.tag)
        elif war.state == 'warEnded':
            if war is None:
                pass
            if war.is_cwl:
                await asyncio.sleep(2)
                tags_list = [item for elem in war.league_group.rounds for item in elem]
                clan_tags = []
                async for x in self.bot.coc_events_imp.get_league_wars(war_tags=tags_list, clan_tag=war.clan.tag):
                    try:
                        clan_tags.append(x.opponent.tag)
                    except AttributeError:
                        clan_tags.append(x.opponent.tag)
                cwl_round = await war_rounds(clan_tags, war.opponent.tag)
                if cwl_round == 1:
                    query = "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 2:
                    query = "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 3:
                    query = "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 4:
                    query = "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 5:
                    query = "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                elif cwl_round == 6:
                    query = "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                else:
                    query = "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", war.clan.tag
                    if None in [n[1] for n in query]:
                        m = await cwl_end_message(war, cwl_round)
                        await self.bot.get_channel([n[0] for n in query][0]).send(embed=m)
                    else:
                        m = await cwl_end_message(war, cwl_round)
                        channel = self.bot.get_channel([n[0] for n in query][0])
                        message = await channel.fetch_message([n[1] for n in query][0])
                        await message.edit(embed=m)
                    to_up = "UPDATE clan_war_feed SET cwl=$1 WHERE clan_tag=$2"
                    await self.bot.db.execute(to_up, False, war.clan.tag)
            else:
                to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                if None in [n[1] for n in to_fetch]:
                    m = await war_message(war)
                    await asyncio.sleep(2)
                    await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=m)
                    to_update = "UPDATE clan_war_feed SET message_id=NULL, update=NULL WHERE clan_tag=$1"
                    await self.bot.db.execute(to_update, war.clan.tag)
                    if war.clan.tag in self.bot.war_tags:
                        self.bot.war_tags.remove(war.clan.tag)
                else:
                    m = await war_message(war)
                    await asyncio.sleep(2)
                    channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                    message = await channel.fetch_message([n[1] for n in to_fetch][0])
                    await message.edit(embed=m)
                    to_update = "UPDATE clan_war_feed SET message_id=NULL, update=NULL WHERE clan_tag=$1"
                    await self.bot.db.execute(to_update, war.clan.tag)
                    if war.clan.tag in self.bot.war_tags:
                        self.bot.war_tags.remove(war.clan.tag)

    @tasks.loop(minutes=50)
    async def war_message_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            if len(self.bot.war_tags) == 0:
                pass
            else:
                for x in self.bot.war_tags:
                    war = await self.bot.coc_war.get_current_war(x)
                    to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id from clan_war_feed WHERE clan_tag=$1", x)
                    if war is None:
                        a = coc.WarRound.current_preparation
                    else:
                        a = coc.WarRound.current_war
                    war = await self.bot.coc.get_current_war(x, cwl_round=a)
                    if not war.is_cwl:
                        await asyncio.sleep(4)
                        if war.state == "inWar":
                            mess = await war_message(war)
                            channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                            message = await channel.fetch_message([n[1] for n in to_fetch][0])
                            await message.edit(embed=mess)
                        elif war.state == "warEnded":
                            mess = await war_message(war)
                            channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                            message = await channel.fetch_message([n[1] for n in to_fetch][0])
                            await message.edit(embed=mess)
                            to_update = "UPDATE clan_war_feed SET update=NULL WHERE clan_tag=$1"
                            await self.bot.db.execute(to_update, war.clan.tag)
                            if x in self.bot.war_tags:
                                self.bot.war_tags.remove(x)
                    else:
                        await asyncio.sleep(4)
                        tags_list = [item for elem in war.league_group.rounds for item in elem]
                        clan_tags = []
                        async for y in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=x):
                            try:
                                clan_tags.append(y.opponent.tag)
                            except AttributeError:
                                clan_tags.append(y.opponent.tag)
                        r_check = await war_rounds(clan_tags, war.opponent.tag)
                        if r_check == 1:
                            query = await self.bot.db.fetch("SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            else:
                                m = await cwl_prep_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                        elif r_check == 2:
                            query = await self.bot.db.fetch("SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                        elif r_check == 3:
                            query = await self.bot.db.fetch("SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                        elif r_check == 4:
                            query = await self.bot.db.fetch("SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                        elif r_check == 5:
                            query = await self.bot.db.fetch("SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                        elif r_check == 6:
                            query = await self.bot.db.fetch("SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", x)
                            if war.state == 'inWar':
                                m = await cwl_war_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            elif war.state == 'warEnded':
                                m = await cwl_end_message(war, r_check)
                                channel = self.bot.get_channel([n[0] for n in query][0])
                                message = await channel.fetch_message([n[1] for n in query][0])
                                await message.edit(embed=m)
                            query_to_update = "UPDATE clan_war_feed SET update=$1, cwl=$2 WHERE clan_tag=$3"
                            await self.bot.db.execute(query_to_update, None, True, x)
                            if x in self.bot.war_tags:
                                self.bot.war_tags.remove(x)

    async def cwl_last_war_update(self):
        if self.bot.maintenance is True:
            pass
        else:
            query = await self.bot.db.fetch("SELECT clan_tag from clan_war_feed WHERE cwl IS True")
            if None in [n[0] for n in query]:
                pass
            else:
                for x in [n[0] for n in query]:
                    war = await self.bot.coc_events_imp.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
                    m = ''
                    to_fetch = await self.bot.db.fetch("SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", x)
                    if war.state == 'inWar':
                        m = await cwl_war_message(war, 7)
                    elif war.state == 'warEnded':
                        m = await cwl_end_message(war, 7)
                        to_update = "UPDATE clan_war_feed SET cwl=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, None, x)
                    channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                    message = await channel.fetch_message([n[1] for n in to_fetch][0])
                    await message.edit(embed=m)


def setup(bot):
    bot.add_cog(War_Events(bot))
