import datetime as dt
import logging
import time
from datetime import datetime
from typing import TYPE_CHECKING

import discord
import humanize
import pytz  # type: ignore
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks
from discord.http import handle_message_parameters

from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import donation_board, embed_update, super_troops_board
from cogs.utils.time_danny import human_timedelta
from cogs.utils.war_events_helper import war_attacks, war_message

if TYPE_CHECKING:
    from bot import ClashFreak

log = logging.getLogger("Boards Syncer")


class SyncerHelper:
    __slots__ = ("bot", "clan", "opponent", "channel_id", "message_id", "content", "missed_one", "missed_two")

    def __init__(self, bot, **kwargs) -> None:
        self.bot: ClashFreak = bot
        data = kwargs.get
        self.clan = kwargs.pop("clan")
        self.opponent = data("opponent")
        self.channel_id = data("channel_id")
        self.message_id = data("message_id")
        self.content = data("content")
        self.missed_one = data("missed_one")
        self.missed_two = data("missed_two")

    async def stop_board(self, query):
        if self.clan:
            await self.bot.db.execute(query, self.clan.tag)

    async def edit_message(self):
        time.sleep(1.5)
        assert self.clan and self.content
        with handle_message_parameters(embed=self.content) as params:
            assert self.channel_id and self.message_id
            await self.bot.http.edit_message(self.channel_id, self.message_id, params=params)

    async def update_clan_embed(self):
        try:
            await self.edit_message()
        except (discord.Forbidden, discord.NotFound):
            query = """UPDATE clan_embed SET toggle = FALSE WHERE clan_tag = $1"""
            await self.stop_board(query)
            log.info(f"Stopping clan embed for {self.clan.name}({self.clan.tag})")

    async def update_donation_board(self):
        try:
            await self.edit_message()
        except (discord.Forbidden, discord.NotFound):
            query = """UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"""
            await self.stop_board(query)
            log.info(f"Stopping donation board for {self.clan.name}({self.clan.tag})")

    async def update_online_board(self):
        try:
            await self.edit_message()
        except (discord.Forbidden, discord.NotFound):
            query = """UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"""
            await self.stop_board(query)
            log.info(f"Stopping last online for {self.clan.name}({self.clan.tag})")

    async def update_games_board(self):
        try:
            await self.edit_message()
        except (discord.Forbidden, discord.NotFound):
            query = """UPDATE clan_cg_board SET channel_id = NULL, message_id = NULL WHERE clan_tag = $1"""
            await self.stop_board(query)
            log.info(f"Stopping clan games board for {self.clan.name}({self.clan.tag})")

    async def update_super_troops(self):
        try:
            await self.edit_message()
        except (discord.Forbidden, discord.NotFound) as exc:
            query = """UPDATE clan_super_troops_board SET toggle = False WHERE clan_tag = $1"""
            await self.stop_board(query)
            log.info(f"Stopping super troops board for {self.clan.name}({self.clan.tag}) Reason: {exc}")


class BoardSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot: ClashFreak = bot
        self.check_clan_games_time.start()
        self.bot.scheduler.add_job(self.clan_embed_update, CronTrigger(minute="45", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(self.donation_board_update, CronTrigger(minute="15", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(
            self.last_online_board_update, CronTrigger(minute="59, 30", timezone=self.bot.time_zone)
        )
        self.bot.scheduler.add_job(
            self.clan_games_board_update, CronTrigger(minute="59, 30", timezone=self.bot.time_zone)
        )
        self.bot.scheduler.add_job(self.war_message_update, CronTrigger(minute="40", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(
            self.super_troops_board_update,
            CronTrigger(hour="1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23", timezone=self.bot.time_zone),
        )

    def cog_unload(self):
        scheduler_tasks = [
            self.clan_embed_update,
            self.donation_board_update,
            self.last_online_board_update,
            self.clan_games_board_update,
            self.war_message_update,
            self.super_troops_board_update,
        ]
        self.bot.scheduler.remove_job(*scheduler_tasks)

    @tasks.loop(seconds=5.0)
    async def check_clan_games_time(self):
        current_date = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%d")
        current_time = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%H:%M")
        if "22" <= current_date <= "28":
            if current_date == "22" and current_time > "11:42":
                self.bot.clan_games = True
            elif current_date in ["23", "24", "25", "26", "27", "28"]:
                self.bot.clan_games = current_date != "28" or current_time <= "14:59"

    async def clan_embed_update(self):
        query = """SELECT clan_tag, channel_id, message_id, requirements FROM clan_embed WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        embed_data = {
            n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"], "requirements": n["requirements"]}
            for n in fetch
        }

        log.info(f"Starting clan embed update for {len(fetch)} clans")
        start = time.perf_counter()
        try:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch)):
                message = await embed_update(clan, embed_data[clan.tag].get("requirements"))
                syncer = SyncerHelper(
                    self.bot,
                    clan=clan,
                    channel_id=embed_data[clan.tag].get("channel"),
                    message_id=embed_data[clan.tag].get("message"),
                    content=message,
                )
                await syncer.update_clan_embed()
        except:
            log.exception("Something went wrong!")
            return
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished clan embed update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def donation_board_update(self):
        query = """SELECT clan_tag, channel_id, message_id, type FROM clan_donation_board WHERE
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {
            n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"], "type": n["type"]} for n in fetch
        }
        log.info(f"Starting clan donation board update for {len(fetch)} clans")
        start = time.perf_counter()
        try:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                message_update = await donation_board(self, clan, data[clan.tag].get("type"))
                syncer = SyncerHelper(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    type=data[clan.tag].get("type"),
                    content=message_update,
                )
                await syncer.update_donation_board()
        except:
            log.exception("Something went wrong!")
            return

        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished donation board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def last_online_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id FROM clan_last_online_board WHERE channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"]} for n in fetch}
        log.info(f"Starting last online board update for {len(fetch)} clans")
        start = time.perf_counter()
        try:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                colour = await clan_embed_colour(clan.level)
                query = """SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 ORDER BY
                           last_updated DESC NULLS LAST"""
                fetch_data = await self.bot.db.fetch(query, clan.tag)

                last_online_data = ""
                last_online = [(n["last_updated"], n["player_name"]) for n in fetch_data]
                for details in last_online:
                    converted_time = (
                        f"{human_timedelta(details[0], accuracy=2, brief=True, suffix=False)}"
                        if details[0] is not None
                        else str(None)
                    )
                    last_online_data += f"{converted_time:<13}{details[1]}\n"
                embed = discord.Embed(
                    description=f"```Last Online  In Game Name\n{last_online_data}```",
                    colour=colour,
                    timestamp=discord.utils.utcnow(),
                )
                assert self.bot.user
                embed.set_footer(text="Last updated", icon_url=self.bot.user.display_avatar.url)
                embed.set_author(name=clan.name, icon_url=clan.badge.url)
                syncer = SyncerHelper(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=embed,
                )
                await syncer.update_online_board()
        except:
            log.exception("Something went wrong!")
            return
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished last online board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def clan_games_board_update(self):
        if not self.bot.clan_games:
            return

        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id from clan_cg_board WHERE message_id IS NOT NULL AND
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"]} for n in fetch}
        log.info(f"Starting games board update for {len(fetch)} clans")
        start = time.perf_counter()
        try:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                query = """SELECT player_name, new_points FROM clan_games_points WHERE clan_tag = $1 ORDER BY new_points
                            DESC"""
                data_to_fetch = await self.bot.db.fetch(query, clan.tag)
                games_data = [(n["player_name"], n["new_points"]) for n in data_to_fetch]

                final_points = ""
                point = 0
                for idx, details in enumerate(games_data):
                    details = list(details)
                    details[1] = min(details[1], 4000)
                    final_points += f"{idx + 1:<3}{details[1]:>5}  {details[0]}\n"
                    point += details[1]
                embed = discord.Embed(colour=0x7289DA, timestamp=discord.utils.utcnow())
                embed.set_author(name=clan.name, icon_url=clan.badge.url)
                embed.description = (
                    f"**Clan Games Scoreboard {datetime.now().strftime('%B %Y')}**\n"
                    f"```# Points  In Game Name\n{final_points}```"
                )
                embed.set_footer(text=f"Total Points - {point}")
                syncer = SyncerHelper(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=embed,
                )
                await syncer.update_games_board()
        except:
            log.exception("Something went wrong!")
            return
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished games board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def safe_edit_war_message(self, details: SyncerHelper) -> None:
        if not details.clan or not details.content:
            return
        try:
            with handle_message_parameters(embed=details.content) as params:
                await self.bot.http.edit_message(details.channel_id, details.message_id, params=params)  # type: ignore
        except discord.HTTPException:
            log.exception(f"Not updating war message for {details.clan.name}({details.clan.tag})")
            return

        if details.missed_one and details.missed_two and details.opponent is not None:
            try:
                embed = discord.Embed()
                embed.title = details.clan.name
                embed.url = details.clan.share_link
                embed.set_thumbnail(url=details.clan.badge.small)
                if len(details.missed_one) > 3:
                    embed.description = (
                        f"War Ended Against: {details.opponent.name}\n\n**One Attack Missed:**\n"
                        f"{details.missed_one}"
                    )

                    with handle_message_parameters(embed=embed) as params:
                        await self.bot.http.send_message(details.channel_id, params=params)  # type: ignore

                if len(details.missed_two) > 3:
                    embed.description = (
                        f"War Ended Against: {details.opponent.name}\n\n**Two Attacks Missed:**\n"
                        f"{details.missed_two}"
                    )
                    with handle_message_parameters(embed=embed) as params:
                        await self.bot.http.send_message(details.channel_id, params=params)  # type: ignore
            except discord.HTTPException:
                log.exception(f"Not updating war message for {details.clan.name}({details.clan.tag})")
                return
            except IndexError:
                pass

    async def war_message_update(self):
        query = """SELECT clan_tag, channel_id, message_id, missed_message FROM clan_war_feed WHERE update IS TRUE AND
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)
        log.info(f"Starting war message update for {len(fetch)} clans")
        start = time.perf_counter()
        count = 0
        if fetch:
            clan_details = {
                n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"], "missed": n["missed_message"]}
                for n in fetch
            }

            async for war in self.bot.coc_war.get_clan_wars((n[0] for n in fetch)):
                if war.clan.tag is not None:
                    message = await war_message(war, set_footer=True)
                    channel_id = clan_details[war.clan.tag].get("channel")
                    message_id = clan_details[war.clan.tag].get("message")
                    missed = clan_details[war.clan.tag].get("missed_message")
                    if war.state == "inWar":
                        count += 1
                        await self.safe_edit_war_message(
                            SyncerHelper(
                                self.bot, clan=war.clan, channel_id=channel_id, message_id=message_id, content=message
                            )
                        )
                    elif war.state == "warEnded":
                        count += 1
                        message = await war_message(war)
                        if missed is not True:
                            one_attack, two_attacks = war_attacks(war)
                            await self.safe_edit_war_message(
                                SyncerHelper(
                                    self.bot,
                                    clan=war.clan,
                                    opponent=war.opponent,
                                    channel_id=channel_id,
                                    message_id=message_id,
                                    content=message,
                                    missed_one=one_attack,
                                    missed_two=two_attacks,
                                )
                            )
                        else:
                            await self.safe_edit_war_message(
                                SyncerHelper(
                                    self.bot,
                                    clan=war.clan,
                                    channel_id=channel_id,
                                    message_id=message_id,
                                    content=message,
                                )
                            )
                            to_update = """UPDATE clan_war_feed SET update = NULL, missed_message = TRUE WHERE
                                           clan_tag = $1"""
                            await self.bot.db.execute(to_update, war.clan.tag)
                        to_update = """UPDATE clan_war_feed SET message_id = NULL, update = NULL, missed_message =
                                           TRUE WHERE clan_tag = $1"""
                        await self.bot.db.execute(to_update, war.clan.tag)
        ms = (time.perf_counter() - start) * 1000
        log.info(
            f"Finished war message update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))} for [{count}]"
            " clans"
        )

    async def super_troops_board_update(self):
        query = """SELECT clan_tag, channel_id, message_id FROM clan_super_troops_board WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        data = {n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"]} for n in fetch}
        log.info(f"Starting super troops board update for {len(fetch)} clans")
        start = time.perf_counter()
        try:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                message_update = await super_troops_board(clan)
                syncer = SyncerHelper(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=message_update,
                )
                await syncer.update_super_troops()
        except:
            log.exception("Something went wrong!")
            return
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished super troops board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")


def setup(bot):
    bot.add_cog(BoardSyncer(bot))
