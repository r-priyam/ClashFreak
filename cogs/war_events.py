import asyncio
import datetime
import logging
import traceback

import discord
from apscheduler.triggers.cron import CronTrigger
from asyncpg import PostgresConnectionError
from discord.ext import commands, tasks

from cogs.utils import emojis
from cogs.utils.war_events_helper import war_message

log = logging.getLogger(__name__)


# noinspection PyUnusedLocal
class WarEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_clan_war.start()
        self.check_clan_war.add_exception_type(PostgresConnectionError)

        self.war_batch_data = []
        self.war_tags = []
        self.war_batch_lock = asyncio.Lock(loop=bot.loop)

        self.bot.scheduler.add_job(self.delete_cwl_data, CronTrigger(day='01', hour='10', minute='00',
                                                                     timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(self.load_cwl_checker, CronTrigger(day='01', hour='13', minute='30',
                                                                      timezone=self.bot.time_zone))
        self.tasks = [self.check_clan_war]

    @property
    def cog_tasks(self) -> tasks:
        return self.tasks

    def cog_unload(self):
        self.check_clan_war.cancel()

    async def load_cwl_checker(self):
        self.bot.load_extension('cogs.cwl_war_events')
        log.info('Loaded Cog file to check CWL War')

    async def delete_cwl_data(self):
        query = """UPDATE clan_war_feed SET message_1 = NULL, message_2 = NULL, message_3 = NULL, message_4 = NULL,
                   message_5 = NULL, message_6 = NULL, message_7 = NULL WHERE clan_tag IS NOT NULL
        """
        await self.bot.db.execute(query)

    @staticmethod
    async def attacks_message(war):
        numbers = {'won': emojis.green_numbers, 'lost': emojis.red_numbers, 'tie': emojis.yellow_numbers}
        war_attacks = []
        one_attack = ''
        two_attack = ''
        for attack in war.attacks:
            war_attacks.append(attack.attacker_tag)
        for member in war.clan.members:
            summary = war_attacks.count(member.tag)
            if summary == 1:
                one_attack += f'{numbers[war.status][member.map_position]:<3}{member.name:<17}\n'
            else:
                if summary == 2:
                    continue
                two_attack += f'{numbers[war.status][member.map_position]:<3}{member.name:<17}\n'

        embeds = []
        if len(one_attack) > 5:
            one_embed = discord.Embed(
                description=f'**War Ended Against**\n{war.opponent.name}\n\nOne attack missed -\n{one_attack}')
            one_embed.set_author(name=f'{war.clan.name}', icon_url=f'{war.clan.badge.medium}')
            embeds.append(one_embed)
        if len(two_attack) > 5:
            two_embed = discord.Embed(
                description=f'Two attacks missed -\n{two_attack}')
            embeds.append(two_embed)
        return embeds

    @tasks.loop(minutes=10)
    async def check_clan_war(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance:
            return
        query = """SELECT clan_tag, opponent_tag, channel_id, message_id, missed_message, update FROM clan_war_feed
                   WHERE channel_id IS NOT NULL AND cwl IS NULL"""
        fetch = await self.bot.db.fetch(query)
        clan_details = {n['clan_tag']: {'opponent': n['opponent_tag'], 'channel': n['channel_id'],
                                        'message_id': n['message_id'], 'missed_message': n['missed_message'],
                                        'update': n['update']}
                        for n in fetch}

        async for war in self.bot.coc_war.get_clan_wars((n[0] for n in fetch), cache=False, update_cache=False):
            if war.clan.tag is not None:
                update = clan_details[war.clan.tag].get('update')
                opponent_tag = clan_details[war.clan.tag].get('opponent')
                channel_id = clan_details[war.clan.tag].get('channel')
                message_id = clan_details[war.clan.tag].get('message_id')

                if opponent_tag == war.opponent.tag:
                    if war.state == 'inWar':
                        query = """UPDATE clan_war_feed SET update = TRUE WHERE clan_tag = $1"""
                        await self.bot.db.execute(query, war.clan.tag)
                    elif war.state == 'warEnded':
                        end_message = await war_message(war)
                        missed_message = await self.attacks_message(war)
                        to_update = """UPDATE clan_war_feed SET message_id = NULL, update = NULL, missed_message =
                                           TRUE WHERE clan_tag = $1"""

                        if update is True:
                            try:
                                channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
                            except (discord.Forbidden, discord.NotFound):
                                query = 'UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1'
                                await self.bot.db.execute(query, war.clan.tag)
                                log.exception(f'stopping war feed for {war.clan.name}({war.clan.tag})')
                                continue

                            if clan_details[war.clan.tag].get('missed_message') is not True:
                                try:
                                    await channel.send(embed=missed_message[0])
                                    await channel.send(embed=missed_message[1])
                                except (discord.Forbidden, discord.NotFound, IndexError):
                                    pass
                            try:
                                message = await channel.fetch_message(message_id)
                                await message.edit(embed=end_message)
                                await self.bot.db.execute(to_update, war.clan.tag)
                            except (discord.Forbidden, discord.NotFound):
                                pass
                else:
                    message = await war_message(war)
                    try:
                        channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
                    except (discord.Forbidden, discord.NotFound):
                        query = 'UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1'
                        await self.bot.db.execute(query, war.clan.tag)
                        log.exception(f'stopping war feed for {war.clan.name}({war.clan.tag})')
                        continue

                    if war.state != 'warEnded':
                        try:
                            message = await channel.send(embed=message)
                        except (discord.Forbidden, discord.NotFound):
                            query = 'UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1'
                            log.exception(f'stopping war feed for {war.clan.name}({war.clan.tag})')
                            await self.bot.db.execute(query, war.clan.tag)
                            pass

                        async with self.war_batch_lock:
                            self.war_batch_data.append({'clan_tag': war.clan.tag,
                                                        'opponent_tag': war.opponent.tag,
                                                        'update': True if war.state == 'inWar' else False,
                                                        'message_id': message.id if message else None,
                                                        'missed_message': False if war.state in ('preparation', 'inWar')
                                                        else True})
                        await asyncio.sleep(0.01)

                        if self.war_batch_data:
                            async with self.war_batch_lock:
                                query = """INSERT INTO clan_war_feed (clan_tag, opponent_tag, update, message_id,
                                           missed_message) SELECT x.clan_tag, x.opponent_tag, x.update, x.message_id,
                                           x.missed_message FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT,
                                           opponent_tag TEXT, update BOOLEAN, message_id BIGINT, missed_message
                                           BOOLEAN) ON CONFLICT(clan_tag) DO UPDATE SET opponent_tag =
                                           excluded.opponent_tag, update = excluded.update, message_id =
                                           excluded.message_id, missed_message = excluded.missed_message
                                        """
                                await self.bot.db.execute(query, self.war_batch_data)
                                self.war_batch_data.clear()
                    else:
                        end_message = await war_message(war)
                        missed_message = await self.attacks_message(war)
                        to_update = """UPDATE clan_war_feed SET message_id = NULL, update = NULL, missed_message =
                                       TRUE, opponent_tag = $1 WHERE clan_tag = $2"""
                        try:
                            await channel.send(embed=end_message)
                            await self.bot.db.execute(to_update, war.opponent.tag, war.clan.tag)
                        except (discord.Forbidden, discord.NotFound):
                            pass
                        if clan_details[war.clan.tag].get('missed_message') is not True:
                            try:
                                await channel.send(embed=missed_message[0])
                                await channel.send(embed=missed_message[1])
                            except (discord.Forbidden, discord.NotFound, IndexError):
                                pass
        log.info('Checked all clan wars at %s', datetime.datetime.utcnow())

    @check_clan_war.error
    async def cog_task_error(self, error):
        full_traceback = ''.join(traceback.format_exception(type(error), error, error.__traceback__))
        await self.bot.get_channel(837216565065285682).send(full_traceback)


def setup(bot):
    bot.add_cog(WarEvents(bot))
