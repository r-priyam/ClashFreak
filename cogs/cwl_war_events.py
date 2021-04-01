import coc
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks
import discord
import logging

from cogs.utils.war_events_helper import cwl_prep_message, cwl_end_message, cwl_war_message

log = logging.getLogger(__name__)


async def war_rounds(clan_tags, opponent_tag):
    for i, j in enumerate(clan_tags):
        if j == opponent_tag:
            return i + 1


class CwlWarEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_cwl_war.start()
        self.bot.scheduler.add_job(self.cwl_last_war_update,
                                   CronTrigger(day='07, 08, 09, 10, 11, 12, 13, 14', minute='30',
                                               timezone=pytz.timezone('Asia/Kolkata')))

    def cog_unload(self):
        self.check_cwl_war.cancel()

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

    @tasks.loop(minutes=10)
    async def check_cwl_war(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch(
            "SELECT clan_tag from clan_war_feed WHERE channel_id IS NOT NULL AND cwl IS NULL")
        if len([n[0] for n in query]) == 0:
            pass
        else:
            for x in [n[0] for n in query]:
                try:
                    war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
                except coc.PrivateWarLog:
                    continue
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
        print('Checked Clans CWL War!')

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
                            "SELECT channel_id, message_1 from clan_war_feed WHERE clan_tag=$1", x)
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
                    elif r_check == 2:
                        query = await self.bot.db.fetch(
                            "SELECT channel_id, message_2 from clan_war_feed WHERE clan_tag=$1", x)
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
                        query = await self.bot.db.fetch(
                            "SELECT channel_id, message_3 from clan_war_feed WHERE clan_tag=$1", x)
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
                        query = await self.bot.db.fetch(
                            "SELECT channel_id, message_4 from clan_war_feed WHERE clan_tag=$1", x)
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
                        query = await self.bot.db.fetch(
                            "SELECT channel_id, message_5 from clan_war_feed WHERE clan_tag=$1", x)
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
                        query = await self.bot.db.fetch(
                            "SELECT channel_id, message_6 from clan_war_feed WHERE clan_tag=$1", x)
                        if war.state == 'inWar':
                            m = await cwl_war_message(war, r_check)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=m)
                        if war.state == 'warEnded':
                            m = await cwl_end_message(war, r_check)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=m)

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
                    m = ''
                    to_fetch = await self.bot.db.fetch(
                        "SELECT channel_id, message_7 from clan_war_feed WHERE clan_tag=$1", x)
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
    bot.add_cog(CwlWarEvents(bot))
