from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime

import coc
import discord
from discord.ext import commands, tasks

from core import ClashFreak

log = logging.getLogger(__name__)


# noinspection PyBroadException
class ClanGames(commands.Cog):
    def __init__(self, bot):
        self.bot: ClashFreak = bot

        self.clan_games_event_adder.start()
        self.update_cg_data.start()
        self.boards_checker.start()

        self.games_batch_data_update = []
        self.games_batch_lock_update = asyncio.Lock(loop=asyncio.get_running_loop())

        self.games_batch_data_insert = []
        self.games_batch_lock_insert = asyncio.Lock(loop=asyncio.get_running_loop())

        self.bot.coc_events_imp.add_events(self.on_clan_member_join)
        self.bot.coc_events_imp.add_events(self.on_clan_member_leave)

    def cog_unload(self):
        self.bot.coc_events_imp.remove_events(self.on_clan_member_join, self.on_clan_member_leave)
        self.clan_games_event_adder.cancel()
        self.boards_checker.cancel()
        self.update_cg_data.cancel()

    @tasks.loop(seconds=5.0)
    async def clan_games_event_adder(self):
        if not self.bot.clan_games:
            return
        self.bot.coc_events_imp.add_clan_updates(*self.bot.clan_games_tags)

    @tasks.loop(minutes=5)
    async def boards_checker(self):
        if not self.bot.clan_games:
            return

        query = """SELECT clan_tag, channel_id from clan_cg_board WHERE message_id IS NULL AND channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        if fetch:
            clan_details = {n["clan_tag"]: n["channel_id"] for n in fetch}
            for clan_tag, channel_id in clan_details.items():
                try:
                    clan = await self.bot.coc_events_imp.get_clan(clan_tag)
                    embed = discord.Embed(
                        description=f"Clan Games scoreboard for {datetime.now().strftime('%B')}.\n"
                        f"Data will be  updated soon!",
                        colour=0x7289DA,
                    )
                    embed.set_author(name=clan.name, icon_url=clan.badge.url)
                    try:
                        channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
                    except discord.HTTPException:
                        query = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
                        await self.bot.db.execute(query, clan_tag)
                        return

                    try:
                        message = await channel.send(embed=embed)
                        query = """UPDATE clan_cg_board SET message_id=$1 WHERE clan_tag=$2"""
                        await self.bot.db.execute(query, message.id, clan_tag)
                    except (discord.Forbidden, discord.NotFound):
                        query = """UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"""
                        await self.bot.db.execute(query, clan_tag)
                except Exception as exc:
                    log.warning(f"Failed to run new clan boards syncer {exc}")

    async def clan_games_insert(self):
        query = """SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL"""
        clan_tags = [n[0] for n in await self.bot.db.fetch(query)]

        log.info("Starting clan games data update loop for %s clans", len(clan_tags))
        query = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, new_points, clan_name,
                   clan_tag) SELECT x.player_name, x.player_tag, x.cg_point, x.new_points, x.clan_name,
                   x.clan_tag FROM jsonb_to_recordset($1::jsonb) AS x(player_name TEXT, player_tag TEXT,
                   cg_point BIGINT, new_points INT, clan_name TEXT, clan_tag TEXT) ON CONFLICT (player_tag)
                   DO UPDATE SET new_points = excluded.cg_point - clan_games_points.cg_point
                """
        start = time.perf_counter()
        while clan_tags:
            _sliced = [clan_tags.pop(0) for _ in range(min(10, len(clan_tags)))]
            async for clan in self.bot.coc_events_imp.get_clans(_sliced, update_cache=False, cache=False):
                async for p in clan.get_detailed_members():
                    _points = p.get_achievement("Games Champion").value if p.get_achievement("Games Champion") else 0
                    self.games_batch_data_update.append(
                        {
                            "player_name": p.name,
                            "player_tag": p.tag,
                            "cg_point": _points,
                            "new_points": 0,
                            "clan_name": p.clan.name if p.clan else None,
                            "clan_tag": p.clan.tag if p.clan else None,
                        }
                    )
                await asyncio.sleep(0.01)
            await self.bot.db.execute(query, self.games_batch_data_update)
            self.games_batch_data_update.clear()
        log.info(f"Loop for clan games updates finished. Took {(time.perf_counter() - start) * 1000}ms")

    @tasks.loop(minutes=30)
    async def update_cg_data(self):
        if self.bot.clan_games is False:
            return

        async with self.games_batch_lock_update:
            await self.clan_games_insert()

    @coc.ClanEvents.member_join()  # type: ignore
    async def on_clan_member_join(self, member, clan):
        if not self.bot.clan_games:
            return

        query = """SELECT new_points FROM clan_games_points WHERE player_tag=$1"""
        fetch = await self.bot.db.fetchrow(query, member.tag)
        if not fetch:
            try:
                player = await self.bot.coc_events_imp.get_player(member.tag)
            except:
                return

            query = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated,
                       clan_name, clan_tag)VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    """
            try:
                await self.bot.db.execute(
                    query,
                    player.name,
                    player.tag,
                    player.get_achievement("Games Champion").value,
                    datetime.utcnow().strftime("%B"),
                    0,
                    datetime.utcnow(),
                    player.clan.name,
                    clan.tag,
                )
                log.debug(f"Added {player.name} in database for {clan.name}{clan.tag}")
            except:
                return

        elif fetch["new_points"] == 0:
            try:
                query = """UPDATE clan_games_points SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"""
                await self.bot.db.execute(query, clan.name, clan.tag, member.tag)
                log.debug(f"Updated clan name and tag for player tag {member.tag} because CG point is 0")
            except:
                return

    @coc.ClanEvents.member_leave()  # type: ignore
    async def on_clan_member_leave(self, member, clan):
        if not self.bot.clan_games:
            return

        query = """SELECT cg_point FROM clan_games_points WHERE player_tag=$1"""
        fetch = await self.bot.db.fetchrow(query, member.tag)
        if fetch:
            try:
                player = await self.bot.coc_events_imp.get_player(member.tag)
            except:
                return

            if player.get_achievement("Games Champion").value - fetch["cg_point"] == 0:
                query = """UPDATE clan_games_points SET clan_name = NULL, clan_tag = NULL WHERE player_tag=$1"""
                try:
                    await self.bot.db.execute(query, member.tag)
                    log.debug(f"Updated Clan Name and tag for {player.name}, Previous point == 0")
                except:
                    return
            else:
                score = player.get_achievement("Games Champion").value - fetch["cg_point"]
                query = """UPDATE clan_games_points SET new_points = $1, last_updated = $2
                           WHERE player_tag = $3 and clan_tag = $4
                        """
                try:
                    await self.bot.db.execute(query, score, datetime.utcnow(), player.tag, clan.tag)
                    log.debug(f"Not updating clan name and tag for {player.tag}. Previous point - {score}")
                except:
                    return


async def setup(bot):
    await bot.add_cog(ClanGames(bot))
