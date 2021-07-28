import datetime as dt
import logging
import time
from datetime import datetime

import discord
import humanize
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import donation_board, embed_update, super_troops_board
from cogs.utils.time_danny import human_timedelta
from cogs.utils.war_events_helper import war_message, war_attacks

log = logging.getLogger("Boards Syncer")


class Details:
    __slots__ = ("bot", "clan", "opponent", "channel_id", "message_id", "type", "content", "missed_one", "missed_two")

    def __init__(self, bot, **kwargs) -> None:
        self.bot = bot
        data = kwargs.get
        self.clan = data("clan")
        self.opponent = data("opponent")
        self.channel_id = data("channel_id")
        self.message_id = data("message_id")
        self.type = data("type")
        self.content = data("content")
        self.missed_one = data("missed_one")
        self.missed_two = data("missed_two")

    @property
    def channel(self) -> discord.TextChannel:
        return self.bot.get_channel(self.channel_id)


class BoardsSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.clan_games = False
        self.check_clan_games_time.start()
        self.bot.scheduler.add_job(self.clan_embed_update, CronTrigger(minute="59", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(self.donation_board_update, CronTrigger(minute="59", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(
            self.last_online_board_update, CronTrigger(minute="59, 30", timezone=self.bot.time_zone)
        )
        self.bot.scheduler.add_job(
            self.clan_games_board_update, CronTrigger(minute="59, 30", timezone=self.bot.time_zone)
        )
        self.bot.scheduler.add_job(self.war_message_update, CronTrigger(minute="59, 30", timezone=self.bot.time_zone))
        self.bot.scheduler.add_job(
            self.super_troops_board_update,
            CronTrigger(hour="1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23"),
            timezone=self.bot.time_zone,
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
                if current_date == "28" and current_time > "14:59":
                    self.bot.clan_games = False
                else:
                    self.bot.clan_games = True

    async def safe_update_embed(self, details: Details) -> None:
        if details.clan:
            query = """UPDATE clan_embed SET toggle = FALSE WHERE clan_tag = $1"""

            if details.channel is None:
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping clan embed for {details.clan.name}({details.clan.tag})")
                return
            try:
                message = await details.channel.fetch_message(details.message_id)
                await message.edit(embed=details.content)
            except (discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping clan embed for {details.clan.name}({details.clan.tag})")
                return

    async def clan_embed_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id, requirements FROM clan_embed WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        embed_data = {
            n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"], "requirements": n["requirements"]}
            for n in fetch
        }

        log.info(f"Starting clan embed update for {len(fetch)} clans")
        start = time.perf_counter()
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            message = await embed_update(clan, embed_data[clan.tag].get("requirements"))
            await self.safe_update_embed(
                Details(
                    bot=self.bot,
                    clan=clan,
                    channel_id=embed_data[clan.tag].get("channel"),
                    message_id=embed_data[clan.tag].get("message"),
                    content=message,
                )
            )
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished clan embed update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def safe_edit_donation_board(self, details: Details) -> None:
        if details.clan:
            query = """UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"""

            if details.channel is None:
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping donation board for {details.clan.name}({details.clan.tag})")
                return

            if details.content is not None:
                try:
                    message = await details.channel.fetch_message(details.message_id)
                    await message.edit(embed=details.content)
                except (discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, details.clan.tag)
                    log.exception(f"stoping donation board for {details.clan.name}({details.clan.tag})")
                    return

    async def donation_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id, type FROM clan_donation_board WHERE
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {
            n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"], "type": n["type"]} for n in fetch
        }
        log.info(f"Starting clan donation board update for {len(fetch)} clans")
        start = time.perf_counter()
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            message_update = await donation_board(self, clan, data[clan.tag].get("type"))
            await self.safe_edit_donation_board(
                Details(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    type=data[clan.tag].get("type"),
                    content=message_update,
                )
            )

        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished donation board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def safe_edit_last_online_board(self, details: Details) -> None:
        if details.clan:
            query = """UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"""

            if details.channel is None:
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping last online board for {details.clan.name}({details.clan.tag})")
                return

            try:
                message = await details.channel.fetch_message(details.message_id)
                await message.edit(embed=details.content)
            except (discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping last online board for {details.clan.name}({details.clan.tag})")
                return

    async def last_online_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id FROM clan_last_online_board WHERE channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"]} for n in fetch}
        log.info(f"Starting last online board update for {len(fetch)} clans")
        start = time.perf_counter()
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            colour = await clan_embed_colour(clan.level)
            query = """SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 ORDER BY last_updated
                       DESC NULLS LAST"""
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
                timestamp=datetime.utcnow(),
            )
            embed.set_footer(text="Last updated", icon_url=self.bot.user.avatar_url)
            embed.set_author(name=clan.name, icon_url=clan.badge.url)
            await self.safe_edit_last_online_board(
                Details(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=embed,
                )
            )
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished last online board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    async def safe_edit_clan_games_board(self, details: Details) -> None:
        if details.clan:
            query = """UPDATE clan_cg_board SET channel_id = NULL, message_id = NULL WHERE clan_tag = $1"""

            if details.channel is None:
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping clan games board for {details.clan.name}({details.clan.tag})")
                return

            try:
                message = await details.channel.fetch_message(details.message_id)
                await message.edit(embed=details.content)
            except (discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping clan games board for {details.clan.name}({details.clan.tag})")
                return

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
            embed = discord.Embed(colour=0x7289DA, timestamp=datetime.utcnow())
            embed.set_author(name=clan.name, icon_url=clan.badge.url)
            embed.description = (
                f"**Clan Games Scoreboard {datetime.now().strftime('%B %Y')}**\n"
                f"```# Points  In Game Name\n{final_points}```"
            )
            embed.set_footer(text=f"Total Points - {point}")
            await self.safe_edit_clan_games_board(
                Details(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=embed,
                )
            )
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished games board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")

    @staticmethod
    async def safe_edit_war_message(details: Details) -> None:
        if details.channel is None:
            return

        if details.clan:
            try:
                message = await details.channel.fetch_message(details.message_id)
                await message.edit(embed=details.content)
            except discord.HTTPException:
                log.exception(f"not updating war message for {details.clan.name}({details.clan.tag})")
                return

            if details.missed_one and details.missed_two and details.opponent is not None:
                try:
                    e = discord.Embed()
                    e.title = details.clan.name
                    e.url = details.clan.share_link
                    e.set_thumbnail(url=details.clan.badge.small)
                    if len(details.missed_one) > 3:
                        e.description = (
                            f"War Ended Against: {details.opponent.name}\n\n**One Attack Missed:**\n"
                            f"{details.missed_one}"
                        )
                        await details.channel.send(embed=e)

                    if len(details.missed_two) > 3:
                        e.description = (
                            f"War Ended Against: {details.opponent.name}\n\n**Two Attacks Missed:**\n"
                            f"{details.missed_two}"
                        )
                        await details.channel.send(embed=e)
                except discord.HTTPException:
                    log.exception(f"not updating war message for {details.clan.name}({details.clan.tag})")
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
                            Details(
                                self.bot, clan=war.clan, channel_id=channel_id, message_id=message_id, content=message
                            )
                        )
                    elif war.state == "warEnded":
                        count += 1
                        message = await war_message(war)
                        if missed is not True:
                            one_attack, two_attacks = war_attacks(war)
                            await self.safe_edit_war_message(
                                Details(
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
                                Details(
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

    async def safe_edit_super_troops_board(self, details: Details) -> None:
        if details.clan:
            query = "UPDATE clan_super_troops_board SET toggle = False WHERE clan_tag = $1"

            if details.channel is None:
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping super troops board for {details.clan.name}({details.clan.tag})")
                return

            try:
                message = await details.channel.fetch_message(details.message_id)
                await message.edit(embed=details.content)
            except (discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, details.clan.tag)
                log.exception(f"stoping super troops board for {details.clan.name}({details.clan.tag})")
                return

    async def super_troops_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id FROM clan_super_troops_board WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        data = {n["clan_tag"]: {"channel": n["channel_id"], "message": n["message_id"]} for n in fetch}
        log.info(f"Starting super troops board update for {len(fetch)} clans")
        start = time.perf_counter()
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            message_update = await super_troops_board(clan)
            await self.safe_edit_super_troops_board(
                Details(
                    self.bot,
                    clan=clan,
                    channel_id=data[clan.tag].get("channel"),
                    message_id=data[clan.tag].get("message"),
                    content=message_update,
                )
            )
        ms = (time.perf_counter() - start) * 1000
        log.info(f"Finished super troops board update in {humanize.naturaldelta(dt.timedelta(milliseconds=ms))}")


def setup(bot):
    bot.add_cog(BoardsSyncer(bot))
