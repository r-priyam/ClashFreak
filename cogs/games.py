import asyncio
import logging
import time
import traceback
from datetime import datetime

import coc
import discord
from discord.ext import commands, tasks

log = logging.getLogger(__name__)


# noinspection PyBroadException
class ClanGames(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.clan_games_event_adder.start()
        self.update_cg_data.start()
        self.boards_checker.start()

        self.games_batch_data_update = []
        self.games_batch_lock_update = asyncio.Lock(loop=bot.loop)

        self.games_batch_data_insert = []
        self.games_batch_lock_insert = asyncio.Lock(loop=bot.loop)

        self.bot.coc_events_imp.add_events(self.on_clan_member_join)
        self.bot.coc_events_imp.add_events(self.on_clan_member_leave)

        self.tasks = [self.clan_games_event_adder, self.update_cg_data, self.boards_checker]

    @property
    def cog_tasks(self) -> tasks:
        return self.tasks

    def cog_unload(self):
        self.bot.coc_events_imp.remove_events(self.on_clan_member_join,
                                              self.on_clan_member_leave)
        self.clan_games_event_adder.cancel()
        self.boards_checker.cancel()
        self.update_cg_data.cancel()

    @tasks.loop(seconds=5.0)
    async def clan_games_event_adder(self):
        if not self.bot.clan_games:
            return
        self.bot.coc_events_imp.add_clan_updates(*self.bot.clan_games_tags)

    @tasks.loop(minutes=10)
    async def boards_checker(self):
        if not self.bot.clan_games:
            return

        cg_board = await self.bot.db.fetch(
            "SELECT clan_tag, channel_id from clan_cg_board WHERE message_id IS NULL AND "
            "channel_id IS NOT NULL")
        if None in [n[0] for n in cg_board]:
            return
        else:
            clan_details = {n["clan_tag"]: n["channel_id"] for n in cg_board}
            for x, y in clan_details.items():
                clan = await self.bot.coc_events_imp.get_clan(x)
                e = discord.Embed(description=f"Clan Games scoreboard for {datetime.now().strftime('%B')}.\n"
                                              f"Data will be  updated soon!", colour=0x7289da)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
                try:
                    await asyncio.sleep(0.5)
                    m = await self.bot.get_channel(y).send(embed=e)
                    await self.bot.db.execute("UPDATE clan_cg_board SET message_id=$1 WHERE clan_tag=$2", m.id, x)
                except (AttributeError, discord.Forbidden, discord.NotFound):
                    query = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
                    await self.bot.db.execute(query, x)

    async def clan_games_insert(self):
        query_player_tags = """SELECT player_tag FROM clan_games_points WHERE clan_tag IS NOT NULL"""
        fetch_tags = await self.bot.db.fetch(query_player_tags)

        query_clan_tags = """SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL"""
        fetch_clan_tags = await self.bot.db.fetch(query_clan_tags)

        player_tags = [n[0] for n in fetch_tags]
        clan_player_tags = []
        async for clan in self.bot.coc_events_imp.get_clans((n[0] for n in fetch_clan_tags), update_cache=False):
            clan_player_tags.extend((p.tag for p in clan.members))

        player_tags_insert = list(dict.fromkeys(set(clan_player_tags) - set(player_tags)))

        query_update = """UPDATE clan_games_points SET clan_name = x.clan_name,
                                                       clan_tag = x.clan_tag,
                                                       new_points = x.cg_point - clan_games_points.cg_point
                        FROM (SELECT x.clan_name, x.clan_tag, x.cg_point, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                        AS x (clan_name TEXT, clan_tag TEXT, cg_point BIGINT, player_tag TEXT)) AS x WHERE 
                        clan_games_points.player_tag = x.player_tag
                        """

        query_insert = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, clan_name, clan_tag)
                                       SELECT x.player_name, x.player_tag, x.cg_point, x.month, x.new_points, x.clan_name, x.clan_tag
                                       FROM jsonb_to_recordset($1::jsonb) AS x(player_name TEXT,
                                                                               player_tag TEXT,
                                                                               cg_point BIGINT,
                                                                               month TEXT,
                                                                               new_points INT,
                                                                               clan_name TEXT,
                                                                               clan_tag TEXT
                                                                               )
                                       ON CONFLICT (player_tag) DO UPDATE SET clan_name = excluded.clan_name,
                                                                              clan_tag = excluded.clan_tag,
                                                                              new_points = excluded.cg_point - clan_games_points.cg_point
                                    """

        start = time.perf_counter()
        log.info(f'Starting loop for player clan games updates. {len(player_tags)} players to update!')
        async for player in self.bot.coc_events_imp.get_players(player_tags, update_cache=False):
            self.games_batch_data_update.append({
                'cg_point': player.get_achievement("Games Champion").value if player.get_achievement("Games Champion") else 0,
                'clan_name': player.clan.name if player.clan else None,
                'clan_tag': player.clan.tag if player.clan else None,
                'player_tag': player.tag
            })
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query_update, self.games_batch_data_update)
        self.games_batch_data_update.clear()
        log.info(f'Loop for clan games updates finished. Took {(time.perf_counter() - start) * 1000}ms')

        if len(player_tags_insert) > 0:
            start = time.perf_counter()
            log.info(f'Starting loop to insert player clan games. {len(player_tags)} players to update!')
            async for player in self.bot.coc_events_imp.get_players(player_tags_insert, update_cache=False):
                self.games_batch_data_insert.append({
                    'player_name': player.name,
                    'player_tag': player.tag,
                    'cg_point': player.get_achievement("Games Champion").value if player.get_achievement("Games Champion") else 0,
                    'month': datetime.utcnow().strftime("%B"),
                    'new_points': 0,
                    'clan_name': player.clan.name if player.clan else None,
                    'clan_tag': player.clan.tag if player.clan else None
                })
                await asyncio.sleep(0.01)
            await self.bot.db.execute(query_insert, self.games_batch_data_insert)
            self.games_batch_data_insert.clear()
            log.info(f'Loop to insert player clan games finished. Took {(time.perf_counter() - start) * 1000}ms')

    @tasks.loop(minutes=30)
    async def update_cg_data(self):
        if self.bot.clan_games is False:
            return
        async with self.games_batch_lock_update:
            await self.clan_games_insert()

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        if not self.bot.clan_games:
            return

        query = await self.bot.db.fetch("SELECT clan_tag, new_points FROM clan_games_points WHERE player_tag=$1",
                                        member.tag)
        if not query:
            player = await self.bot.coc_events_imp.get_player(member.tag)
            if player:
                to_insert = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated,
                    clan_name, clan_tag)VALUES ($1, $2, $3, $4, $5, $6, $7, $8)"""
                try:
                    await self.bot.db.execute(to_insert, player.name, player.tag,
                                              player.get_achievement("Games Champion").value,
                                              datetime.utcnow().strftime("%B"), 0, datetime.utcnow(), player.clan.name,
                                              clan.tag)
                    log.info(f'Added {player.name} in database for {clan.name}{clan.tag} because no previous records found for the player')
                except:
                    pass

        else:
            if [n[1] for n in query][0] == 0:
                try:
                    to_update = "UPDATE clan_games_points SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"
                    await self.bot.db.execute(to_update, clan.name, clan.tag, member.tag)
                    log.info(f'Updated clan name and tag for player tag {member.tag} because CG point is 0')
                except:
                    pass

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        if not self.bot.clan_games:
            return

        query = await self.bot.db.fetch("SELECT clan_tag, cg_point FROM clan_games_points WHERE player_tag=$1",
                                        member.tag)
        if query:
            player = await self.bot.coc_events_imp.get_player(member.tag)
            if player:
                if player.get_achievement("Games Champion").value - [n[1] for n in query][0] == 0:
                    query = "UPDATE clan_games_points SET clan_name = NULL, clan_tag = NULL WHERE player_tag=$1"
                    try:
                        await self.bot.db.execute(query, member.tag)
                        log.info(f'Updated Clan Name and tag for {player.name}, Previous point == 0')
                    except:
                        pass
                else:
                    score = player.get_achievement("Games Champion").value - [n[1] for n in query][0]
                    query = "UPDATE clan_games_points SET new_points = $1, last_updated = $2 WHERE player_tag = $3 and clan_tag = $4"
                    try:
                        await self.bot.db.execute(query, score, datetime.utcnow(), player.tag, clan.tag)
                        log.info(f'Not updating clan name and tag for {player.tag}. Previous point - {score}')
                    except:
                        pass

    @boards_checker.error
    @update_cg_data.error
    @clan_games_event_adder.error
    async def cog_task_error(self, error):
        full_traceback = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        await self.bot.get_channel(837216565065285682).send(full_traceback)


def setup(bot):
    bot.add_cog(ClanGames(bot))
