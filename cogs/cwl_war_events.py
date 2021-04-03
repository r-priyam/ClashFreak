import asyncio
import logging

import coc
import discord
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands

from cogs.utils.war_events_helper import cwl_prep_message, cwl_end_message, cwl_war_message

log = logging.getLogger(__name__)


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class CwlWarEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.scheduler.add_job(self.check_cwl_war,
                                   CronTrigger(day='01, 02, 03, 04, 05, 06, 07, 08, 09, 10', minute='10',
                                               timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.update_cwl_war_message,
                                   CronTrigger(day='02, 03, 04, 05, 06, 07'
                                                   ', 08, 09, 10, 11, 12, 13, 14', minute='45',
                                               timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.update_cwl_end_message,
                                   CronTrigger(day='03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15', minute='00',
                                               timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.cwl_last_war_update,
                                   CronTrigger(day='07, 08, 09, 10, 11, 12, 13, 14', minute='45',
                                               timezone=pytz.timezone('Asia/Kolkata')))

    # def cog_unload(self):
    #     self.update_cwl_war_message.cancel()
    #     self.update_cwl_end_message.cancel()

    async def safe_send(self, clan_tag, channel_id, embed, round_check):
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute("UPDATE clan_war_feed SET channel_id = NULL WHERE channel_id = $1", channel_id)
            return
        try:
            delivered_message = await channel.send(embed=embed)
            query = ""
            if round_check == 1:
                query = 'UPDATE clan_war_feed SET message_1 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 2:
                query = 'UPDATE clan_war_feed SET message_2 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 3:
                query = 'UPDATE clan_war_feed SET message_3 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 4:
                query = 'UPDATE clan_war_feed SET message_4 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 5:
                query = 'UPDATE clan_war_feed SET message_5 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 6:
                query = 'UPDATE clan_war_feed SET message_6 = $1, cwl = TRUE WHERE clan_tag=$2'
            elif round_check == 7:
                query = 'UPDATE clan_war_feed SET message_7 = $1, cwl = TRUE WHERE clan_tag=$2'
            await self.bot.db.execute(query, delivered_message.id, clan_tag)
        except discord.HTTPException:
            await self.bot.db.execute("UPDATE clan_war_feed SET channel_id = NULL WHERE channel_id = $1", channel_id)
            return

    async def safe_edit(self, channel_id, message_id, embed):
        await asyncio.sleep(2)
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute("UPDATE clan_war_feed SET channel_id = NULL WHERE channel_id = $1", channel_id)
            return
        try:
            mess = await channel.fetch_message(message_id)
            await mess.edit(embed=embed)
        except(discord.Forbidden, discord.NotFound):
            return

    async def check_cwl_war(self):
        query = await self.bot.db.fetch(
            "SELECT clan_tag from clan_war_feed WHERE channel_id IS NOT NULL")
        if len([n[0] for n in query]) == 0:
            pass
        else:
            for x in [n[0] for n in query]:
                try:
                    war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
                except (coc.PrivateWarLog, IndexError):
                    continue
                if war:
                    if war.is_cwl:
                        tags_list = [item for elem in war.league_group.rounds for item in elem]
                        clan_tags = []
                        async for y in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=x):
                            try:
                                clan_tags.append(y.opponent.tag)
                            except AttributeError:
                                clan_tags.append(y.opponent.tag)
                        r_check = await war_rounds(clan_tags, war.opponent.tag)
                        if r_check == 1:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        elif r_check == 2:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        elif r_check == 3:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        elif r_check == 4:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        elif r_check == 5:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        elif r_check == 6 and war.state == 'preparation':
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                message = await cwl_prep_message(war, r_check)
                                await self.safe_send(x, [n[0] for n in query][0], message, r_check)
                        else:
                            query = await self.bot.db.fetch(
                                "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag = $1", x)
                            if None in [n[1] for n in query]:
                                if war.state == 'preparation':
                                    # To fetch last day battle/pre or end we have to sue rounds.Prep, So a check.
                                    message = await cwl_prep_message(war, r_check)
                                    await self.safe_send(x, [n[0] for n in query][0], message, r_check)
            log.info('Checked CWL Wars!')

    async def update_cwl_war_message(self):
        query = await self.bot.db.fetch(
            "SELECT clan_tag from clan_war_feed WHERE channel_id IS NOT NULL AND cwl IS TRUE")
        if len([n[0] for n in query]) == 0:
            pass
        else:
            for x in [n[0] for n in query]:
                try:
                    war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_war)
                except coc.PrivateWarLog:
                    continue
                if war:
                    if war.is_cwl:
                        tags_list = [item for elem in war.league_group.rounds for item in elem]
                        clan_tags = []
                        async for y in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=x):
                            try:
                                clan_tags.append(y.opponent.tag)
                            except AttributeError:
                                clan_tags.append(y.opponent.tag)
                        r_check = await war_rounds(clan_tags, war.opponent.tag)
                        query = """SELECT channel_id, message_1, message_2, message_3, message_4, message_5, message_6, 
                                   message_7 from clan_war_feed WHERE clan_tag = $1
                                """
                        fetch = await self.bot.db.fetch(query, x)
                        if war.state == 'inWar':
                            message = await cwl_war_message(war, r_check)
                            if r_check == 1:
                                await self.safe_edit([n[0] for n in fetch][0], [n[1] for n in fetch][0], message)
                            elif r_check == 2:
                                await self.safe_edit([n[0] for n in fetch][0], [n[2] for n in fetch][0], message)
                            elif r_check == 3:
                                await self.safe_edit([n[0] for n in fetch][0], [n[3] for n in fetch][0], message)
                            elif r_check == 4:
                                await self.safe_edit([n[0] for n in fetch][0], [n[4] for n in fetch][0], message)
                            elif r_check == 5:
                                await self.safe_edit([n[0] for n in fetch][0], [n[5] for n in fetch][0], message)
                            elif r_check == 6:
                                await self.safe_edit([n[0] for n in fetch][0], [n[6] for n in fetch][0], message)
            log.info('Updated CWL War messages')

    async def update_cwl_end_message(self):
        query = await self.bot.db.fetch(
            "SELECT clan_tag from clan_war_feed WHERE channel_id IS NOT NULL AND cwl IS TRUE")
        if len([n[0] for n in query]) == 0:
            pass
        else:
            for x in [n[0] for n in query]:
                try:
                    war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.previous_war)
                except (coc.PrivateWarLog, IndexError):
                    continue
                if war:
                    if war.is_cwl:
                        tags_list = [item for elem in war.league_group.rounds for item in elem]
                        clan_tags = []
                        async for y in self.bot.coc.get_league_wars(war_tags=tags_list, clan_tag=x):
                            try:
                                clan_tags.append(y.opponent.tag)
                            except AttributeError:
                                clan_tags.append(y.opponent.tag)
                        round_check = await war_rounds(clan_tags, war.opponent.tag)
                        query = """SELECT channel_id, message_1, message_2, message_3, message_4, message_5, message_6
                                   FROM clan_war_feed WHERE clan_tag = $1
                                """
                        fetch = await self.bot.db.fetch(query, x)
                        if war.state == 'warEnded':
                            message = await cwl_end_message(war, round_check)
                            if round_check == 1:
                                await self.safe_edit([n[0] for n in fetch][0], [n[1] for n in fetch][0], message)
                            elif round_check == 2:
                                await self.safe_edit([n[0] for n in fetch][0], [n[2] for n in fetch][0], message)
                            elif round_check == 3:
                                await self.safe_edit([n[0] for n in fetch][0], [n[3] for n in fetch][0], message)
                            elif round_check == 4:
                                await self.safe_edit([n[0] for n in fetch][0], [n[4] for n in fetch][0], message)
                            elif round_check == 5:
                                await self.safe_edit([n[0] for n in fetch][0], [n[5] for n in fetch][0], message)
                            elif round_check == 6:
                                await self.safe_edit([n[0] for n in fetch][0], [n[6] for n in fetch][0], message)
            log.info('Updated CWL last war end message')

    async def cwl_last_war_update(self):
        if self.bot.maintenance is True:
            pass
        else:
            query = await self.bot.db.fetch("SELECT clan_tag from clan_war_feed WHERE cwl IS TRUE")
            if None in [n[0] for n in query]:
                pass
            else:
                for x in [n[0] for n in query]:
                    war = await self.bot.coc_events_imp.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
                    message = ''
                    to_fetch = await self.bot.db.fetch(
                        "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", x)
                    if war.state == 'inWar':
                        message = await cwl_war_message(war, 7)
                    elif war.state == 'warEnded':
                        message = await cwl_end_message(war, 7)
                        to_update = "UPDATE clan_war_feed SET cwl=$1 WHERE clan_tag=$2"
                        await self.bot.db.execute(to_update, None, x)
                    await self.safe_edit([n[0] for n in to_fetch][0], [n[1] for n in to_fetch][0], message)
        log.info('Last war message updated')


def setup(bot):
    bot.add_cog(CwlWarEvents(bot))
