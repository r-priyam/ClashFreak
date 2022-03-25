from __future__ import annotations

import asyncio
import logging
import traceback
from datetime import datetime

import asyncpg
import coc
from discord.ext import commands, tasks

from core import ClashFreak

log = logging.getLogger(__name__)


class LastOnline(commands.Cog):
    def __init__(self, bot):
        self.bot: ClashFreak = bot

        self.join_batch_data = []
        self.join_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.leave_batch_data = []
        self.leave_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.donation_batch_data = []
        self.donation_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.last_online_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.activity_tracker_batch_data = []
        self.activity_tracker_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.update_batch_data = []
        self.update_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.insert_activity.start()
        self.insert_join_data.start()
        self.insert_leave_data.start()
        self.insert_activity_donation.start()
        self.insert_activity_tracker_data.start()

        self.insert_activity.add_exception_type(asyncpg.PostgresConnectionError)
        self.insert_join_data.add_exception_type(asyncpg.PostgresConnectionError)
        self.insert_leave_data.add_exception_type(asyncpg.PostgresConnectionError)
        self.insert_activity_donation.add_exception_type(asyncpg.PostgresConnectionError)
        self.insert_activity_tracker_data.add_exception_type(asyncpg.PostgresConnectionError)

        event_listeners = (
            self.on_clan_member_join,
            self.on_clan_member_leave,
            self.on_clan_member_update,
            self.on_clan_member_donation,
        )
        self.bot.coc_last_online.add_events(*event_listeners)

    def cog_unload(self):
        self.insert_leave_data.cancel()
        self.insert_join_data.cancel()
        self.insert_activity.cancel()
        self.insert_activity_tracker_data.cancel()
        self.insert_activity_donation.cancel()
        event_listeners = (
            self.on_clan_member_join,
            self.on_clan_member_leave,
            self.on_clan_member_update,
            self.on_clan_member_donation,
        )
        self.bot.coc_last_online.remove_events(*event_listeners)

    async def bulk_insert_leave_data(self):
        if self.leave_batch_data:
            query = """UPDATE last_online_data SET clan_tag = NULL
                           FROM (SELECT x.player_tag FROM jsonb_to_recordset($1::jsonb)
                           AS x (player_tag TEXT)) AS x WHERE last_online_data.player_tag = x.player_tag
                        """

            await self.bot.db.execute(query, self.leave_batch_data)
            self.leave_batch_data.clear()

    async def bulk_insert_join_data(self):
        if self.join_batch_data:
            query = """INSERT INTO last_online_data (clan_tag, player_name, player_tag) SELECT x.clan_tag, x.player_name,
                   x.player_tag FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, player_name TEXT, player_tag
                   TEXT) ON CONFLICT (player_tag) DO UPDATE SET clan_tag = excluded.clan_tag, player_name =
                   excluded.player_name
                """

            await self.bot.db.execute(query, self.join_batch_data)
            self.join_batch_data.clear()

    async def bulk_insert_activity_tracker_data(self):
        if self.activity_tracker_batch_data:
            query = """INSERT INTO clan_activity_tracker (clan_tag, player_tag, recorded_at) SELECT x.clan_tag,
                   x.player_tag, x.recorded_at FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, player_tag TEXT,
                   recorded_at TIMESTAMP)"""

            await self.bot.db.execute(query, self.activity_tracker_batch_data)
            self.activity_tracker_batch_data.clear()

    async def bulk_insert_activity_data(self):
        if self.update_batch_data:
            query = """UPDATE last_online_data SET clan_tag = x.clan_tag, last_updated = x.last_updated FROM (SELECT
                   x.clan_tag, x.last_updated, x.player_tag FROM jsonb_to_recordset($1::jsonb) AS x (clan_tag TEXT,
                   last_updated TIMESTAMP, player_tag TEXT)) AS x WHERE last_online_data.player_tag = x.player_tag"""

            await self.bot.db.execute(query, self.update_batch_data)
            self.update_batch_data.clear()

    async def bulk_insert_activity_donation(self):
        if self.donation_batch_data:
            query = """UPDATE last_online_data SET clan_tag = x.clan_tag, last_updated = x.last_updated
                   FROM (SELECT x.clan_tag, x.last_updated, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x (clan_tag TEXT, last_updated TIMESTAMP, player_tag TEXT)) AS x WHERE
                   last_online_data.player_tag = x.player_tag
                """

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

    @coc.ClanEvents.member_name()
    @coc.ClanEvents.member_versus_trophies()  # type: ignore
    async def on_clan_member_update(self, old_member, new_member):
        async with self.update_batch_lock:
            log.debug(f"Received event for {old_member.name}")
            self.donation_batch_data.append(
                {
                    "clan_tag": new_member.clan.tag,
                    "player_name": new_member.name,
                    "player_tag": new_member.tag,
                    "last_updated": datetime.utcnow().isoformat(),
                }
            )
        async with self.activity_tracker_batch_lock:
            self.activity_tracker_batch_data.append(
                {
                    "clan_tag": new_member.clan.tag,
                    "player_tag": new_member.tag,
                    "recorded_at": datetime.utcnow().isoformat(),
                }
            )

    @coc.ClanEvents.member_donations()  # type: ignore
    async def on_clan_member_donation(self, old_member, new_member):
        if new_member.donations != 0:
            async with self.donation_batch_lock:
                log.debug(f"Received event for {old_member.name}")
                self.donation_batch_data.append(
                    {
                        "clan_tag": new_member.clan.tag,
                        "player_name": new_member.name,
                        "player_tag": new_member.tag,
                        "last_updated": datetime.utcnow().isoformat(),
                    }
                )
            async with self.activity_tracker_batch_lock:
                self.activity_tracker_batch_data.append(
                    {
                        "clan_tag": new_member.clan.tag,
                        "player_tag": new_member.tag,
                        "recorded_at": datetime.utcnow().isoformat(),
                    }
                )

    @coc.ClanEvents.member_join()  # type: ignore
    async def on_clan_member_join(self, member, clan):
        async with self.join_batch_lock:
            log.debug(f"Received event for {member.name}")
            self.join_batch_data.append({"clan_tag": clan.tag, "player_name": member.name, "player_tag": member.tag})

    # noinspection PyUnusedLocal
    @coc.ClanEvents.member_leave()  # type: ignore
    async def on_clan_member_leave(self, member, _):
        async with self.leave_batch_lock:
            log.debug(f"Received event for {member.name}")
            self.leave_batch_data.append({"player_tag": member.tag})

    @insert_activity.error
    @insert_join_data.error
    @insert_leave_data.error
    @insert_activity_donation.error
    @insert_activity_tracker_data.error
    async def cog_task_error(self, error):
        full_traceback = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        await self.bot.get_channel(837216565065285682).send(full_traceback)


async def setup(bot):
    await bot.add_cog(LastOnline(bot))
