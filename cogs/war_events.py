import asyncio
import datetime
import logging
from typing import TYPE_CHECKING

import discord
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

if TYPE_CHECKING:
    from bot import ClashFreak

from cogs.utils.war_events_helper import war_attacks, war_message

log = logging.getLogger(__name__)


class WarSyncer:
    def __init__(self, fetch, bot, war, db) -> None:
        self.bot = bot
        self.db = db
        self.war = war
        self.opponent_tag: str = fetch["opponent_tag"]
        self.prep_time = fetch["prep_time"]
        self._channel_id: int = fetch["channel_id"]
        self.message_id: int = fetch["message_id"]
        self.update = fetch["update"]
        self.missed_message = fetch["missed_message"]

    @property
    def war_check(self) -> bool:
        return self.war.opponent.tag == self.opponent_tag and self.war.preparation_start_time.time == self.prep_time

    async def war_message(self) -> discord.Embed:
        return await war_message(self.war, set_footer=True)

    async def stop_war_feed(self) -> None:
        query = """UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query, self.war.clan.tag)

    async def war_end_updater(self) -> None:
        query = """UPDATE clan_war_feed SET message_id = NULL, update = NULL, missed_message = TRUE, opponent_tag = $1
                   WHERE clan_tag = $2"""
        await self.db.execute(query, self.war.opponent.tag, self.war.clan.tag)

    async def send_message(self, db_insert=True, stop_feed=False, edit=False) -> None:
        query = """INSERT INTO clan_war_feed (clan_tag, opponent_tag, update, message_id, missed_message, prep_time)
                   VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT(clan_tag) DO UPDATE SET
                   opponent_tag = excluded.opponent_tag, update = excluded.update, message_id = excluded.message_id,
                   missed_message = excluded.missed_message, prep_time = excluded.prep_time
                """
        try:
            channel = self.bot.get_channel(self._channel_id)
        except (discord.Forbidden, discord.NotFound):
            if stop_feed:
                await self.stop_war_feed()
            return

        try:
            if edit:
                message = await channel.fetch_message(self.message_id)
                await message.edit(embed=await self.war_message())
                return
            try:
                message = await channel.send(embed=await self.war_message())
            except:
                await self.stop_war_feed()
                return

            if db_insert:
                await self.db.execute(
                    query,
                    self.war.clan.tag,
                    self.war.opponent.tag,
                    self.war.state == "inWar",
                    message.id,
                    self.war.state not in ("preparation", "inWar"),
                    self.war.preparation_start_time.time,
                )
        except (discord.Forbidden, discord.NotFound):
            if stop_feed:
                await self.stop_war_feed()
            return

    async def send_attacks(self) -> None:
        try:
            channel = self.bot.get_channel(self._channel_id)
        except discord.HTTPException:
            return

        one_attack, two_attacks = war_attacks(self.war)
        e = discord.Embed()
        e.title = self.war.clan.name
        e.url = self.war.clan.share_link
        e.set_thumbnail(url=self.war.clan.badge.small)
        try:
            if len(one_attack) > 0:
                e.description = f"War Ended Against: {self.war.opponent.name}\n\n**One Attack Missed:**\n{one_attack}"
                await channel.send(embed=e)

            if len(two_attacks) > 0:
                e.description = f"War Ended Against: {self.war.opponent.name}\n\n**Two Attacks Missed:**\n{two_attacks}"
                await channel.send(embed=e)
        except discord.HTTPException:
            return

    @classmethod
    async def war_data(cls, **kwargs):
        db = kwargs.pop("db")
        query = """SELECT clan_tag, prep_time, opponent_tag, channel_id, message_id, missed_message, update FROM
                   clan_war_feed WHERE clan_tag= $1"""
        war = kwargs.pop("war")
        fetch = await db.fetchrow(query, war.clan.tag)
        return cls(fetch, kwargs.pop("bot"), war, db)

    async def war_syncer(self) -> None:
        if self.war_check:
            if self.war.state == "inWar":
                if self.update:
                    # return as update row in db is already updated, No false db calls.
                    return
                query = """UPDATE clan_war_feed SET update = TRUE WHERE clan_tag = $1"""
                await self.db.execute(query, self.war.clan.tag)
                return

            if self.war.state == "warEnded" and self.update:
                if self.message_id:
                    await self.send_message(db_insert=False, stop_feed=True, edit=True)
                else:
                    await self.send_message(db_insert=False, stop_feed=True)
                if self.missed_message is not True:
                    await self.send_attacks()
                await self.war_end_updater()
                return
        else:
            if self.war.state != "warEnded":
                await self.send_message(db_insert=True, stop_feed=True)
                return

            await self.send_message(db_insert=True)  # insert prep time of ended war in the database for the check.
            await self.send_attacks()
            await self.war_end_updater()


class WarEvents(commands.Cog):
    def __init__(self, bot):
        self.bot: ClashFreak = bot
        self.check_clan_war.start()

        self.war_tasks = {}
        self.war_batch_lock = asyncio.Lock(loop=asyncio.get_running_loop())

        self.bot.scheduler.add_job(
            self.delete_cwl_data, CronTrigger(day="01", hour="10", minute="00", timezone=self.bot.time_zone)
        )
        self.bot.scheduler.add_job(
            self.load_cwl_checker, CronTrigger(day="01", hour="13", minute="30", timezone=self.bot.time_zone)
        )

    def cog_unload(self):
        self.check_clan_war.cancel()

    async def load_cwl_checker(self):
        self.bot.load_extension("cogs.cwl_war_events")
        log.info("Loaded Cog file to check CWL War")

    async def delete_cwl_data(self):
        query = """UPDATE clan_war_feed SET message_1 = NULL, message_2 = NULL, message_3 = NULL, message_4 = NULL,
                   message_5 = NULL, message_6 = NULL, message_7 = NULL WHERE clan_tag IS NOT NULL"""
        await self.bot.db.execute(query)

    async def sleep_for_war_end(self, war, war_id):
        await asyncio.sleep(war.end_time.seconds_until - 600)
        while True:
            try:
                new_war = await self.bot.coc_events.get_clan_war(war.clan_tag)
            except Exception as exc:
                log.info("exception occurred trying to fetch war for %s, exc: %s", war.clan_tag, exc)
                self.war_tasks.pop(war.clan_tag)
                return

            if not new_war:
                pass
            elif new_war.state == "inWar":
                war = new_war
                await asyncio.sleep(war.end_time.seconds_until)
                continue

            if new_war.state != "warEnded":
                new_war = war

            attacks_to_load = [
                {
                    "clan_tag": new_war.clan_tag,
                    "opponent_tag": new_war.opponent.tag,
                    "prep_start_time": new_war.preparation_start_time.time.isoformat(),
                    "player_tag": attack.attacker_tag,
                    "defender_tag": attack.defender_tag,
                    "attack_order": attack.order,
                    "stars": attack.stars,
                    "destruction": attack.destruction,
                    "load_time": datetime.datetime.utcnow().isoformat(),
                    "war_id": war_id,
                }
                for attack in new_war.clan.attacks
            ]

            query = """INSERT INTO war_attacks (clan_tag, opponent_tag, prep_start_time, player_tag, defender_tag,
                       attack_order, stars, destruction, load_time, war_id) SELECT x.clan_tag, x.opponent_tag,
                       x.prep_start_time, x.player_tag, x.defender_tag, x.attack_order, x.stars, x.destruction,
                       x.load_time, x.war_id FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT,
                       opponent_tag TEXT, prep_start_time TIMESTAMP, player_tag TEXT, defender_tag TEXT,
                       attack_order INTEGER, stars INTEGER, destruction DECIMAL, load_time TIMESTAMP, war_id BIGINT)
                       RETURNING 1
                    """
            result = await self.bot.db.fetch(query, attacks_to_load)
            log.info("saving %s attacks for %s clan because war ended.", len(result), new_war.clan_tag)

            max_attacks = max(len(member.attacks) for member in new_war.clan.members)
            missed_attacks = [
                {
                    "clan_tag": new_war.clan_tag,
                    "opponent_tag": new_war.opponent.tag,
                    "prep_start_time": new_war.preparation_start_time.time.isoformat(),
                    "player_tag": member.tag,
                    "attacks_missed": max_attacks - len(member.attacks),
                    "load_time": datetime.datetime.utcnow().isoformat(),
                    "war_id": war_id,
                }
                for member in new_war.clan.members
                if len(member.attacks) != max_attacks
            ]

            query = """INSERT INTO war_missed_attacks (clan_tag, opponent_tag, prep_start_time, player_tag,
                       attacks_missed, load_time, war_id) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time,
                       x.player_tag, x.attacks_missed, x.load_time, x.war_id FROM jsonb_to_recordset($1::jsonb)
                       AS x(clan_tag TEXT, opponent_tag TEXT, prep_start_time TIMESTAMP, player_tag TEXT,
                       attacks_missed INTEGER, load_time TIMESTAMP, war_id BIGINT)
                       ON CONFLICT (prep_start_time, clan_tag, player_tag) DO NOTHING RETURNING 1
                    """
            result = await self.bot.db.fetch(query, missed_attacks)
            log.info(
                "saving %s missed attacks for %s clan because war ended. Unique id %s",
                len(result),
                new_war.clan_tag,
                war_id,
            )
            self.war_tasks.pop(new_war.clan_tag)
            query = """UPDATE war_records SET end_time = $1, result = $2 WHERE war_id = $3"""
            await self.bot.db.execute(query, new_war.end_time.time, war.status, war_id)
            return

    async def load_war(self, war):
        if war.clan_tag in self.war_tasks:
            return
        if not (war and war.end_time):
            log.info("skipping war %s, clan_tag %s", war, war.clan_tag)
            return

        try:
            now = datetime.datetime.utcnow()
            maybe_load = []
            if war.end_time.time > now:
                # create task to execute when war ends.
                # inserting the data in war records at this time only so to make easy insert.
                query = """INSERT INTO war_records (clan_tag, opponent_tag, opponent_name, prep_time)
                           VALUES ($1, $2, $3, $4) ON CONFLICT (clan_tag, opponent_tag, prep_time)
                           DO UPDATE SET war_id = war_records.war_id RETURNING war_id
                        """
                war_id = await self.bot.db.fetchrow(
                    query,
                    war.clan_tag,
                    war.opponent.tag,
                    war.opponent.name,
                    war.preparation_start_time.time,
                )
                log.info("creating war task for %s clan tag Id: %s", war.clan_tag, war_id["war_id"])
                await self.bot.wait_until_ready()
                self.war_tasks[war.clan_tag] = self.bot.loop.create_task(self.sleep_for_war_end(war, war_id["war_id"]))
                return

            query = """SELECT war_id FROM war_records WHERE clan_tag = $1 AND opponent_tag = $2 AND prep_time = $3"""
            fetch = await self.bot.db.fetchrow(query, war.clan.tag, war.opponent.tag, war.preparation_start_time.time)
            if not fetch:
                query = """INSERT INTO war_records (clan_tag, opponent_tag, opponent_name, prep_time)
                           VALUES ($1, $2, $3, $4) ON CONFLICT (clan_tag, opponent_tag, prep_time)
                           DO NOTHING RETURNING war_id
                        """
                fetch = await self.bot.db.fetchrow(
                    query,
                    war.clan_tag,
                    war.opponent.tag,
                    war.opponent.name,
                    war.preparation_start_time.time,
                )
            war_id = fetch["war_id"]
            log.debug("starting war end loop for %s clan tag", war.clan_tag)
            query = """SELECT MAX(attack_order) as max FROM war_attacks WHERE prep_start_time = $1 AND
                clan_tag = $2"""
            fetch = await self.bot.db.fetch(query, war.preparation_start_time.time, war.clan_tag)
            if len(war.clan.attacks) > len(fetch):
                maybe_load.append((war, fetch))

            attacks_to_load = []
            missed_attacks = []
            for war, fetch in maybe_load:
                for attack in war.clan.attacks:
                    if attack.order <= (fetch[0]["max"] or 0):
                        continue

                    attacks_to_load.append(
                        {
                            "clan_tag": war.clan_tag,
                            "opponent_tag": war.opponent.tag,
                            "prep_start_time": war.preparation_start_time.time.isoformat(),
                            "player_tag": attack.attacker_tag,
                            "defender_tag": attack.defender_tag,
                            "attack_order": attack.order,
                            "stars": attack.stars,
                            "destruction": attack.destruction,
                            "load_time": datetime.datetime.utcnow().isoformat(),
                            "war_id": war_id,
                        }
                    )

                max_attacks = max(len(member.attacks) for member in war.clan.members)
                missed_attacks.extend(
                    {
                        "clan_tag": war.clan_tag,
                        "opponent_tag": war.opponent.tag,
                        "prep_start_time": war.preparation_start_time.time.isoformat(),
                        "player_tag": member.tag,
                        "attacks_missed": max_attacks - len(member.attacks),
                        "load_time": datetime.datetime.utcnow().isoformat(),
                        "war_id": war_id,
                    }
                    for member in war.clan.members
                    if len(member.attacks) != max_attacks
                )

            query = """UPDATE war_records SET end_time = $1, result = $2 WHERE war_id = $3"""
            await self.bot.db.execute(query, war.end_time.time, war.status, war_id)

            query = """INSERT INTO war_attacks (clan_tag, opponent_tag, prep_start_time, player_tag, defender_tag,
                       attack_order, stars, destruction, load_time, war_id) SELECT x.clan_tag, x.opponent_tag,
                       x.prep_start_time, x.player_tag, x.defender_tag, x.attack_order, x.stars, x.destruction,
                       x.load_time, x.war_id FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT,
                       opponent_tag TEXT, prep_start_time TIMESTAMP, player_tag TEXT, defender_tag TEXT,
                       attack_order INTEGER, stars INTEGER, destruction DECIMAL, load_time TIMESTAMP, war_id BIGINT)
                    """
            await self.bot.db.execute(query, attacks_to_load)

            query = """INSERT INTO war_missed_attacks (clan_tag, opponent_tag, prep_start_time, player_tag,
                       attacks_missed, load_time, war_id) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time,
                       x.player_tag, x.attacks_missed, x.load_time, x.war_id FROM jsonb_to_recordset($1::jsonb)
                       AS x(clan_tag TEXT, opponent_tag TEXT, prep_start_time TIMESTAMP, player_tag TEXT,
                       attacks_missed INTEGER, load_time TIMESTAMP, war_id BIGINT)
                       ON CONFLICT (prep_start_time, clan_tag, player_tag) DO NOTHING RETURNING 1
                    """
            result = await self.bot.db.fetch(query, missed_attacks)
            log.debug("saving %s missed attacks for %s clan because war ended.", len(result), war.clan.tag)
        except Exception as exc:
            log.exception("failed to run war syncer.", exc)

    @tasks.loop(minutes=10)
    async def check_clan_war(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL AND cwl IS NULL"""
        fetch = await self.bot.db.fetch(query)

        try:
            async for war in self.bot.coc_war.get_clan_wars((n[0] for n in fetch), cache=False, update_cache=False):
                if war.clan.tag is not None:
                    await self.load_war(war)
                    syncer = await WarSyncer.war_data(**{"bot": self.bot, "db": self.bot.db, "war": war})
                    await syncer.war_syncer()
        except Exception as exc:
            log.exception("failed to run war syncer.", exc)


def setup(bot):
    bot.add_cog(WarEvents(bot))
