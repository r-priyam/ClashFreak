import asyncio
import logging
import time
from datetime import datetime

import coc
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

log = logging.getLogger(__name__)


class LastOnline(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.join_batch_data = []
        self.join_batch_lock = asyncio.Lock(loop=bot.loop)

        self.leave_batch_data = []
        self.leave_batch_lock = asyncio.Lock(loop=bot.loop)

        self.donation_batch_data = []
        self.donation_batch_lock = asyncio.Lock(loop=bot.loop)

        self.last_online_batch_lock = asyncio.Lock(loop=bot.loop)

        self.activity_tracker_batch_data = []
        self.activity_tracker_batch_lock = asyncio.Lock(loop=bot.loop)

        self.update_batch_data = []
        self.update_batch_lock = asyncio.Lock(loop=bot.loop)

        self.insert_leave_data.start()
        self.insert_join_data.start()
        self.insert_activity.start()
        self.insert_activity_tracker_data.start()
        self.insert_activity_donation.start()
        self.bot.scheduler.add_job(self.check_last_online,
                                   CronTrigger(hour='18', minute='45', second='00',
                                               timezone=pytz.timezone('Asia/Kolkata')))

        event_listeners = (self.on_clan_member_join,
                           self.on_clan_member_leave,
                           self.on_clan_member_update,
                           self.on_clan_member_donation)
        self.bot.coc_last_online.add_events(*event_listeners)

    def cog_unload(self):
        self.insert_leave_data.cancel()
        self.insert_join_data.cancel()
        self.insert_activity.cancel()
        self.insert_activity_tracker_data.cancel()
        self.insert_activity_donation.cancel()
        event_listeners = (self.on_clan_member_join,
                           self.on_clan_member_leave,
                           self.on_clan_member_update,
                           self.on_clan_member_donation)
        self.bot.coc_last_online.remove_events(*event_listeners)

    async def bulk_insert_leave_data(self):
        query = """UPDATE last_online_data SET clan_name = NULL, clan_tag = NULL
                           FROM (SELECT x.player_tag FROM jsonb_to_recordset($1::jsonb)
                           AS x (player_tag TEXT)) AS x WHERE last_online_data.player_tag = x.player_tag
                        """

        if self.leave_batch_data:
            await self.bot.db.execute(query, self.leave_batch_data)
            self.leave_batch_data.clear()

    async def bulk_insert_join_data(self):
        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, donations)
                           SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag, x.donations FROM jsonb_to_recordset($1::jsonb)
                           AS x(clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT, donations INT) ON CONFLICT (player_tag)
                           DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag, player_name = excluded.player_name,
                           donations = excluded.donations
                """

        if self.join_batch_data:
            await self.bot.db.execute(query, self.join_batch_data)
            self.join_batch_data.clear()

    async def bulk_insert_activity_tracker_data(self):
        query = """INSERT INTO clan_activity_tracker (clan_tag, player_tag, recorded_at)
                                   SELECT x.clan_tag, x.player_tag, x.recorded_at FROM jsonb_to_recordset($1::jsonb)
                                   AS x(clan_tag TEXT, player_tag TEXT, recorded_at TIMESTAMP)
                """

        if self.activity_tracker_batch_data:
            await self.bot.db.execute(query, self.activity_tracker_batch_data)
            self.activity_tracker_batch_data.clear()

    async def bulk_insert_activity_data(self):
        query = """UPDATE last_online_data SET clan_name = x.clan_name,
                                                       clan_tag = x.clan_tag,
                                                       last_updated = x.last_updated
                           FROM (SELECT x.clan_name, x.clan_tag, x.last_updated, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                           AS x (clan_name TEXT, clan_tag TEXT, last_updated TIMESTAMP, player_tag TEXT)) AS x WHERE 
                           last_online_data.player_tag = x.player_tag
                """

        if self.update_batch_data:
            await self.bot.db.execute(query, self.update_batch_data)
            self.update_batch_data.clear()

    async def bulk_insert_activity_donation(self):
        query = """UPDATE last_online_data SET clan_name = x.clan_name,
                                                               clan_tag = x.clan_tag,
                                                               last_updated = x.last_updated
                                   FROM (SELECT x.clan_name, x.clan_tag, x.last_updated, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                                   AS x (clan_name TEXT, clan_tag TEXT, last_updated TIMESTAMP, player_tag TEXT)) AS x WHERE 
                                   last_online_data.player_tag = x.player_tag
                """

        if self.donation_batch_data:
            await self.bot.db.execute(query, self.donation_batch_data)
            self.donation_batch_data.clear()

    @tasks.loop(seconds=10.0)
    async def insert_join_data(self):
        async with self.join_batch_lock:
            await self.bulk_insert_join_data()

    @tasks.loop(seconds=30.0)
    async def insert_leave_data(self):
        async with self.leave_batch_lock:
            await self.bulk_insert_leave_data()

    @tasks.loop(seconds=20.0)
    async def insert_activity_tracker_data(self):
        async with self.activity_tracker_batch_lock:
            await self.bulk_insert_activity_tracker_data()

    @tasks.loop(seconds=10.0)
    async def insert_activity(self):
        async with self.update_batch_lock:
            await self.bulk_insert_activity_data()

    @tasks.loop(seconds=10.0)
    async def insert_activity_donation(self):
        async with self.donation_batch_lock:
            await self.bulk_insert_activity_donation()

    @insert_activity.after_loop
    @insert_join_data.after_loop
    @insert_leave_data.after_loop
    @insert_activity_donation.after_loop
    @insert_activity_tracker_data.after_loop
    async def on_bulks_cancel(self):
        if self.insert_activity.is_being_cancelled() and len(self.update_batch_data) != 0:
            async with self.update_batch_lock:
                await self.bulk_insert_activity_data()

        if self.insert_join_data.is_being_cancelled() and len(self.join_batch_data) != 0:
            async with self.join_batch_lock:
                await self.bulk_insert_join_data()

        if self.insert_leave_data.is_being_cancelled() and len(self.leave_batch_data) != 0:
            async with self.leave_batch_lock:
                await self.bulk_insert_leave_data()

        if self.insert_activity_donation.is_being_cancelled() and len(self.donation_batch_data) != 0:
            async with self.donation_batch_lock:
                await self.bulk_insert_activity_donation()

        if self.insert_activity_tracker_data.is_being_cancelled() and len(self.activity_tracker_batch_data) != 0:
            async with self.activity_tracker_batch_lock:
                await self.bulk_insert_activity_tracker_data()

    async def check_last_online(self):
        start = time.perf_counter()
        to_insert = []
        to_delete = []
        query = await self.bot.db.fetch("SELECT player_tag from last_online_data")
        log.info(f'Player clans check for last online data started {len([n[0] for n in query])}')
        query = """UPDATE last_online_data SET clan_name = x.clan_name,
                                               clan_tag = x.clan_tag
                   FROM (SELECT x.clan_name, x.clan_tag, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x (clan_name TEXT, clan_tag TEXT, player_tag TEXT)) AS x WHERE 
                   last_online_data.player_tag = x.player_tag"""
        async for player in self.bot.coc_events_imp.get_players([n[0] for n in query], update_cache=False):
            if player.clan:
                to_insert.append({'clan_name': player.clan.name,
                                  'clan_tag': player.clan.tag,
                                  'player_tag': player.tag
                                  })
                await asyncio.sleep(0.01)
                await self.bot.db.execute("UPDATE last_online_data SET clan_tag=$1, clan_name=$2 WHERE player_tag=$3",
                                          player.clan.tag, player.clan.name, player.tag)
            else:
                to_delete.append({'clan_name': None,
                                  'clan_tag': None,
                                  'player_tag': player.tag
                                  })
                await asyncio.sleep(0.01)
        if to_insert:
            async with self.last_online_batch_lock:
                await self.bot.db.execute(query, to_insert)
                to_insert.clear()

        if to_delete:
            async with self.last_online_batch_lock:
                await self.bot.db.execute(query, to_delete)
                to_delete.clear()

        player_tags = []
        new_data = []
        query = await self.bot.db.fetch("SELECT clan_tag from clan_last_online_board WHERE channel_id IS NOT NULL")
        async for clan in self.bot.coc_events_imp.get_clans([n[0] for n in query], update_cache=False):
            player_tags.extend((p.tag for p in clan.members))
        async for player in self.bot.coc_events_imp.get_players(player_tags, update_cache=False):
            new_data.append({'clan_name': player.clan.name,
                             'clan_tag': player.clan.tag,
                             'player_name': player.tag,
                             'player_tag': player.tag
                             })
            await asyncio.sleep(0.01)
        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag FROM jsonb_to_recordset($1::jsonb) 
                   AS x(clan_name TEXT,
                   clan_tag TEXT,
                   player_name TEXT,
                   player_tag TEXT)
                   ON CONFLICT DO NOTHING"""
        async with self.last_online_batch_lock:
            await self.bot.db.execute(query, new_data)
        log.info(f'Last online members check done in {(time.perf_counter() - start) * 1000}ms')

    @coc.ClanEvents.member_name()
    @coc.ClanEvents.member_versus_trophies()
    async def on_clan_member_update(self, old_member, new_member):
        async with self.update_batch_lock:
            log.debug(f"Received event for {old_member.name}")
            self.donation_batch_data.append({'clan_name': old_member.clan.name,
                                             'clan_tag': new_member.clan.tag,
                                             'player_name': new_member.name,
                                             'player_tag': new_member.tag,
                                             'last_updated': datetime.utcnow().isoformat()
                                             })
        async with self.activity_tracker_batch_lock:
            self.activity_tracker_batch_data.append({'clan_tag': new_member.clan.tag,
                                                     'player_tag': new_member.tag,
                                                     'recorded_at': datetime.utcnow().isoformat()
                                                     })

    @coc.ClanEvents.member_donations()
    async def on_clan_member_donation(self, old_member, new_member):
        if new_member.donations == 0:
            pass
        else:
            async with self.donation_batch_lock:
                log.debug(f"Received event for {old_member.name}")
                self.donation_batch_data.append({'clan_name': old_member.clan.name,
                                                 'clan_tag': new_member.clan.tag,
                                                 'player_name': new_member.name,
                                                 'player_tag': new_member.tag,
                                                 'last_updated': datetime.utcnow().isoformat()
                                                 })
            async with self.activity_tracker_batch_lock:
                self.activity_tracker_batch_data.append({'clan_tag': new_member.clan.tag,
                                                         'player_tag': new_member.tag,
                                                         'recorded_at': datetime.utcnow().isoformat()
                                                         })

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        player = await self.bot.coc_last_online.get_player(member.tag)
        if player:
            async with self.join_batch_lock:
                log.debug(f"Received event for {member.name}")
                self.join_batch_data.append({'clan_name': clan.name,
                                             'clan_tag': clan.tag,
                                             'player_name': member.name,
                                             'player_tag': member.tag,
                                             'donations': player.get_achievement(
                                                 'Friend in Need').value + player.get_achievement(
                                                 'Sharing is caring').value
                                             })

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        async with self.leave_batch_lock:
            log.debug(f"Received event for {member.name}")
            self.leave_batch_data.append({'clan_name': None,
                                          'clan_tag': None,
                                          'player_tag': member.tag
                                          })


def setup(bot):
    bot.add_cog(LastOnline(bot))
