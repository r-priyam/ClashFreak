import asyncio
import logging
import time
from datetime import datetime

import coc
import discord
from discord.ext import commands, tasks

log = logging.getLogger(__name__)


class Clan_games(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cg_tags.start()
        self.update_cg_data.start()
        self.cg_board_update.start()
        self.boards_checker.start()
        self.bot.coc_events_imp.add_events(self.on_clan_member_join)
        self.bot.coc_events_imp.add_events(self.on_clan_member_leave)

    def cog_unload(self):
        self.bot.coc_events_imp.remove_events(self.on_clan_member_join,
                                              self.on_clan_member_leave)
        self.cg_tags.cancel()
        self.boards_checker.cancel()
        self.update_cg_data.cancel()
        self.cg_board_update.cancel()

    @tasks.loop(seconds=10)
    async def cg_tags(self):
        self.bot.coc_events_imp.add_clan_updates(*self.bot.clan_games_tags)

    @tasks.loop(minutes=10)
    async def boards_checker(self):
        await self.bot.wait_until_ready()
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
                                              f"Data will be updated soon!", colour=0x7289da)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
                try:
                    await asyncio.sleep(0.5)
                    m = await self.bot.get_channel(y).send(embed=e)
                    await self.bot.db.execute("UPDATE clan_cg_board SET message_id=$1 WHERE clan_tag=$2", m.id, x)
                except (AttributeError, discord.Forbidden, discord.NotFound):
                    query = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
                    await self.bot.db.execute(query, x)

    @tasks.loop(minutes=20)
    async def update_cg_data(self):
        await self.bot.wait_until_ready()
        clan_games_tags = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        player_tags = []
        async for clan in self.bot.coc_events_imp.get_clans((n[0] for n in clan_games_tags), update_cache=False):
            player_tags.extend((p.tag for p in clan.members))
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
                   ON CONFLICT (player_tag) DO UPDATE SET clan_name = excluded.clan_name,
                                                          clan_tag = excluded.clan_tag,
                                                          new_points = excluded.cg_point - clan_games_points.cg_point
                """
        to_insert = []
        start = time.perf_counter()
        log.info(f'Starting loop for player clan games updates. {len(player_tags)} players to update!')
        async for player in self.bot.coc_events_imp.get_players(player_tags, update_cache=False):
            to_insert.append({
                'player_name': player.name,
                'player_tag': player.tag,
                'games_points': player.get_achievement("Games Champion").value,
                'month': datetime.utcnow().strftime("%B"),
                'new_points': 0,
                'clan_name': player.clan.name,
                'clan_tag': player.clan.tag
            })
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_insert)
        log.info(f'Loop for clan games updates finished. Took {(time.perf_counter() - start) * 1000}ms')

    @tasks.loop(minutes=30)
    async def cg_board_update(self):
        await self.bot.wait_until_ready()
        query_to_update = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE message_id IS NOT NULL")
        for x in [n[0] for n in query_to_update]:
            query_cg = await self.bot.db.fetch(
                "SELECT channel_id, message_id from clan_cg_board WHERE message_id is not null and clan_tag=$1", x)
            query = await self.bot.db.fetch(
                "SELECT player_name, player_tag, new_points from clan_games_points where clan_tag=$1", x)
            names = {n["player_tag"]: {'name': n["player_name"], 'point': n["new_points"]} for n in query}
            sorted_tuples = sorted(names.items(), key=lambda item: item[1]["point"], reverse=True)
            sorted_dict = {k: v for k, v in sorted_tuples}
            final_points = ""
            point = 0
            for idx, (i, j) in enumerate(sorted_dict.items()):
                if j["point"] > 4000:
                    j["point"] = 4000
                final_points += f'{idx + 1:<3}{j["point"]:>5}  {j["name"]}\n'
                point += j['point']
            clan = await self.bot.coc_events_imp.get_clan(x)
            e = discord.Embed(colour=0x7289da, timestamp=datetime.utcnow())
            e.set_author(name=clan.name, icon_url=clan.badge.url)
            if len(final_points) == 0:
                e.description = f'No one started yet'
            else:
                e.description = f"**Clan Games Scoreboard {datetime.now().strftime('%B %Y')}**\n" \
                                f"```# Points  In Game Name\n{final_points}```"
                e.set_footer(text=f'Total Points - {point}')
            try:
                channel = self.bot.get_channel(*[n[0] for n in query_cg])
                message = await channel.fetch_message(*[n[1] for n in query_cg])
                await message.edit(embed=e)
            except (AttributeError, discord.Forbidden, discord.NotFound):
                query = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query, x)

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        query = await self.bot.db.fetch("SELECT clan_tag, new_points FROM clan_games_points WHERE player_tag=$1",
                                        member.tag)
        if not query:
            player = await self.bot.coc_events_imp.get_player(member.tag)
            try:
                to_insert = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated,
                clan_name, clan_tag)VALUES ($1, $2, $3, $4, $5, $6, $7, $8)"""
                await self.bot.db.execute(to_insert, player.name, player.tag,
                                          player.get_achievement("Games Champion").value,
                                          datetime.utcnow().strftime("%B"), 0, datetime.utcnow(), player.clan.name,
                                          clan.tag)
            except Exception as e:
                print(e)
        else:
            if [n[1] for n in query][0] == 0:
                try:
                    to_update = "UPDATE clan_games_points SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"
                    await self.bot.db.execute(to_update, clan.name, clan.tag, member.tag)
                except Exception as e:
                    print(e)

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        query = await self.bot.db.fetch("SELECT clan_tag, cg_point FROM clan_games_points WHERE player_tag=$1",
                                        member.tag)
        if not query:
            pass  # if a player will join and leave soon then it can't be tracked..
        else:
            player = await self.bot.coc_events_imp.get_player(member.tag)
            if player.get_achievement("Games Champion").value - [n[1] for n in query][0] == 0:
                query_delete = "UPDATE clan_games_points SET clan_name = $1, clan_tag = $1 WHERE player_tag=$2"
                try:
                    await self.bot.db.execute(query_delete, None, member.tag)
                except Exception as e:
                    print(e)
            else:
                score = player.get_achievement("Games Champion").value - [n[1] for n in query][0]
                try:
                    await self.bot.db.execute(
                        "UPDATE clan_games_points SET new_points = $1, last_updated = $2 WHERE player_tag=$3 and clan_tag=$4",
                        score, datetime.utcnow(), player.tag, clan.tag)
                except Exception as e:
                    print(e)


def setup(bot):
    bot.add_cog(Clan_games(bot))
