import asyncio
import logging
import coc
from datetime import datetime
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

from cogs.utils.war_events_helper import war_message, attacks_message

log = logging.getLogger(__name__)


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class WarEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.add_war_event.start()
        self.war_message_update.start()
        self.bot.coc_war.add_events(self.war_update)
        self.bot.scheduler.add_job(self.delete_cwl_data, CronTrigger(day='01', hour='10', minute='00',
                                                                     timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.load_cwl_checker, CronTrigger(day='01', hour='13', minute='30',
                                                                      timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.unload_cwl_checker, CronTrigger(day='15', hour='13', minute='30',
                                                                        timezone=pytz.timezone('Asia/Kolkata')))

    def cog_unload(self):
        self.bot.coc_war.remove_events(self.war_update)
        self.add_war_event.cancel()
        self.war_message_update.cancel()

    async def load_cwl_checker(self):
        self.bot.load_extension("cogs.cwl_war_events")
        log.info('Loaded Cog file to check CWL War')

    async def unload_cwl_checker(self):
        self.bot.unload_extension("cogs.cwl_war_events")
        log.info('Unloaded Cog file to check CWL War')

    async def delete_cwl_data(self):
        query = """UPDATE clan_war_feed SET message_1 = NULL, message_2 = NULL, message_3 = NULL, message_4 = NULL, 
                   message_5 = NULL, message_6 = NULL, message_7 = NULL WHERE clan_tag IS NOT NULL
        """
        await self.bot.db.execute(query)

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
                pass
            if not war.is_cwl:
                to_fetch = await self.bot.db.fetch("SELECT channel_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                message = await war_message(war)
                await asyncio.sleep(2)
                m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                query = 'UPDATE clan_war_feed SET message_id=$1, missed_message=FALSE WHERE clan_tag=$2'
                await self.bot.db.execute(query, m.id, war.clan.tag)
        elif war.state == 'inWar':
            if war is None:
                pass
            if war.is_cwl:
                pass
            else:
                to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id from clan_war_feed WHERE clan_tag=$1",
                                                   war.clan.tag)
                await asyncio.sleep(2)
                m = await war_message(war)
                if [n[1] for n in to_fetch][0] is None:
                    message = await war_message(war)
                    await asyncio.sleep(2)
                    m = await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=message)
                    query = 'UPDATE clan_war_feed SET message_id=$1, update=$2, missed_message=FALSE WHERE clan_tag=$3'
                    await self.bot.db.execute(query, m.id, True, war.clan.tag)
                else:
                    channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                    message = await channel.fetch_message([n[1] for n in to_fetch][0])
                    await message.edit(embed=m)
                query = 'UPDATE clan_war_feed SET update=$1 WHERE clan_tag=$2'
                await self.bot.db.execute(query, True, war.clan.tag)
                self.bot.war_tags.append(war.clan.tag)
        elif war.state == 'warEnded':
            if war is None:
                pass
            if war.is_cwl:
                pass
            else:
                to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id, missed_message from clan_war_feed "
                                                   "WHERE clan_tag=$1", war.clan.tag)
                await asyncio.sleep(1)
                m = await war_message(war)
                channel = self.bot.get_channel([n[0] for n in to_fetch][0])
                if [n[1] for n in to_fetch][0] is None:
                    await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=m)
                else:
                    message = await channel.fetch_message([n[1] for n in to_fetch][0])
                    await message.edit(embed=m)
                if [n[2] for n in to_fetch][0] is False:
                    missed_message = await attacks_message(war)
                    await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=missed_message)
                to_update = "UPDATE clan_war_feed SET message_id = NULL, update = NULL, missed_message = TRUE WHERE " \
                            "clan_tag = $1"
                await self.bot.db.execute(to_update, war.clan.tag)
                if war.clan.tag in self.bot.war_tags:
                    self.bot.war_tags.remove(war.clan.tag)

    @tasks.loop(minutes=45)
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
                    to_fetch = await self.bot.db.fetch("SELECT channel_id, message_id, missed_message from "
                                                       "clan_war_feed WHERE clan_tag=$1", x)
                    if war is None:
                        a = coc.WarRound.current_preparation
                    else:
                        a = coc.WarRound.current_war
                    war = await self.bot.coc.get_current_war(x, cwl_round=a)
                    if not war.is_cwl:
                        await asyncio.sleep(2)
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
                            if [n[2] for n in to_fetch][0] is False:
                                missed_message = await attacks_message(war)
                                await self.bot.get_channel([n[0] for n in to_fetch][0]).send(embed=missed_message)
                            to_update = "UPDATE clan_war_feed SET update=NULL, missed_message=TRUE WHERE clan_tag=$1"
                            await self.bot.db.execute(to_update, war.clan.tag)
                            if x in self.bot.war_tags:
                                self.bot.war_tags.remove(x)
            self.bot.war_feed_sync = datetime.utcnow()


def setup(bot):
    bot.add_cog(WarEvents(bot))
