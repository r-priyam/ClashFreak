from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime

import discord
from apscheduler.triggers.cron import CronTrigger
from coc import utils
from discord.ext import commands

from core import ClashFreak

log = logging.getLogger(__name__)


class DataSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot: ClashFreak = bot
        self.bot.scheduler.add_job(
            self.reset_clan_games,
            CronTrigger(day="22", hour="11", minute="00", second="00", timezone=self.bot.time_zone),
        )
        self.bot.scheduler.add_job(
            self.reset_clan_games_data,
            CronTrigger(day="22", hour="11", minute="30", second="00", timezone=self.bot.time_zone),
        )
        self.bot.scheduler.add_job(
            self.clan_games_new_board,
            CronTrigger(day="22", hour="10", minute="30", second="00", timezone=self.bot.time_zone),
        )
        self.bot.scheduler.add_job(
            self.donation_board_reset,
            CronTrigger(
                month=utils.get_season_end().strftime("%m"),
                day=utils.get_season_end().strftime("%d"),
                hour="10",
                minute="15",
                second="00",
                timezone=self.bot.time_zone,
            ),
            id="01",
        )

    async def safe_send_clan_games_board(self, clan_tag, channel_id, embed):
        await asyncio.sleep(0.5)
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            query = """UPDATE clan_cg_board SET channel_id = NULL WHERE channel_id = $1"""
            await self.bot.db.execute(query, channel_id)
            log.info(f"stopping clan games board for clan tag: {clan_tag}. Failed to get channel.")
            return
        try:
            message = await channel.send(embed=embed)
            query = "UPDATE clan_cg_board SET message_id = $1 WHERE clan_tag = $2"
            await self.bot.db.execute(query, message.id, clan_tag)
        except discord.HTTPException:
            query = """UPDATE clan_cg_board SET channel_id = NULL WHERE channel_id = $1"""
            await self.bot.db.execute(query, channel_id)
            log.info(f"stopping clan games board for clan tag: {clan_tag}. Failed to send message.")
            return

    async def clan_games_new_board(self):
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL")
        clan_details = {n["clan_tag"]: n["channel_id"] for n in query}
        for clan_tag, channel_id in clan_details.items():
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
            e = discord.Embed(
                description=f"Clan Games scoreboard for {datetime.now().strftime('%B')}.\n"
                f"Data will be updated soon!",
                colour=0x7289DA,
            )
            e.set_author(name=clan.name, icon_url=clan.badge.url)
            await self.safe_send_clan_games_board(clan_tag, channel_id, e)
        log.info("All new board have been implemented and database updated")

    async def safe_send_clan_donation_board(self, clan_tag, channel_id, embed):
        await asyncio.sleep(0.5)
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            query = """UPDATE clan_donation_board SET channel_id = NULL WHERE channel_id = $1"""
            await self.bot.db.execute(query, channel_id)
            return
        try:
            message = await channel.send(embed=embed)
            query = "UPDATE clan_donation_board SET message_id = $1 WHERE clan_tag = $2"
            await self.bot.db.execute(query, message.id, clan_tag)
        except discord.HTTPException:
            query = """UPDATE clan_donation_board SET channel_id = NULL WHERE channel_id = $1"""
            await self.bot.db.execute(query, channel_id)
            return

    async def donation_board_reset(self):
        query = "SELECT clan_tag, channel_id from clan_donation_board WHERE channel_id IS NOT NULL"
        fetch = await self.bot.db.fetch(query)
        clan_details = {n["clan_tag"]: n["channel_id"] for n in fetch}
        for clan_tag, channel_id in clan_details.items():
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)

            embed_one = discord.Embed(colour=0x7289DA)
            embed_one.description = "Donation Board for the upcoming clash season data will be updated soon."
            embed_one.set_author(name=clan.name, icon_url=clan.badge.url)
            await self.safe_send_clan_donation_board(clan_tag, channel_id, embed_one)
        log.info("All new clan donation boards have been implemented and database updated")

    async def reset_clan_games(self):
        query = """DELETE FROM clan_games_points WHERE clan_tag IS NOT NULL"""
        await self.bot.db.execute(query)

    async def reset_clan_games_data(self):
        log.info("Clan games data reset started")
        to_update = []
        query = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, clan_name, clan_tag)
                   SELECT x.player_name, x.player_tag, x.games_points, x.month, x.new_points, x.clan_name, x.clan_tag
                   FROM jsonb_to_recordset($1::jsonb) AS x(player_name TEXT,
                                                           player_tag TEXT,
                                                           games_points BIGINT,
                                                           month TEXT,
                                                           new_points INT,
                                                           clan_name TEXT,
                                                           clan_tag TEXT
                                                           )
                   ON CONFLICT (player_tag) DO UPDATE SET player_name = excluded.player_name,
                                                          player_tag = excluded.player_tag,
                                                          cg_point = excluded.cg_point,
                                                          month = excluded.month,
                                                          clan_name = excluded.clan_name,
                                                          clan_tag = excluded.clan_tag,
                                                          new_points = excluded.new_points
                """
        start = time.perf_counter()
        cg_board = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        player_tags = []
        async for clan in self.bot.coc_events_imp.get_clans((n[0] for n in cg_board)):
            player_tags.extend((p.tag for p in clan.members))

        async for member in self.bot.coc_events_imp.get_players(player_tags, update_cache=False):
            to_update.append(
                {
                    "player_name": member.name,
                    "player_tag": member.tag,
                    "games_points": member.get_achievement("Games Champion").value,
                    "month": datetime.utcnow().strftime("%B"),
                    "new_points": 0,
                    "clan_name": member.clan.name,
                    "clan_tag": member.clan.tag,
                }
            )
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_update)
        log.info(f"Clan games data reset done {(time.perf_counter() - start) * 1000}ms")
        self.bot.clan_games = True

    async def clear_clan_activity_data(self):
        query = "DELETE FROM clan_activity_tracker WHERE recorded_at < now() - INTERVAL '30 DAYS'"
        await self.bot.db.execute(query)


async def setup(bot):
    await bot.add_cog(DataSyncer(bot))
