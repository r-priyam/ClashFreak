import asyncio
import datetime
import logging

from discord.ext import commands, tasks

log = logging.getLogger(__name__)


class WarSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.load_wars.start()
        self.war_tasks = {}

    async def sleep_for_war_end(self, war):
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
                }
                for attack in new_war.clan.attacks
            ]

            query = """INSERT INTO war_attacks (clan_tag, opponent_tag, prep_start_time, player_tag, defender_tag,
                       attack_order, stars, destruction) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time,
                       x.player_tag, x.defender_tag, x.attack_order, x.stars, x.destruction FROM
                       jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, opponent_tag TEXT, prep_start_time TIMESTAMP,
                       player_tag TEXT, defender_tag TEXT, attack_order INTEGER, stars INTEGER, destruction DECIMAL)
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
                }
                for member in new_war.clan.members
                if len(member.attacks) != max_attacks
            ]

            query = """INSERT INTO war_missed_attacks (clan_tag, opponent_tag, prep_start_time, player_tag,
                       attacks_missed) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time, x.player_tag,
                       x.attacks_missed FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, opponent_tag TEXT,
                       prep_start_time TIMESTAMP, player_tag TEXT, attacks_missed INTEGER) ON CONFLICT
                       (prep_start_time, clan_tag, player_tag) DO NOTHING RETURNING 1
                    """
            result = await self.bot.db.fetch(query, missed_attacks)
            log.info("saving %s missed attacks for %s clan because war ended.", len(result), new_war.clan_tag)
            self.war_tasks.pop(new_war.clan_tag)
            query = """INSERT INTO war_records (clan_tag, opponent_tag, end_time) VALUES ($1, $2, $3) ON CONFLICT
                       DO NOTHING """
            await self.bot.db.execute(query, new_war.clan_tag, new_war.opponent.tag, new_war.end_time.time.isoformat())
            return

    @tasks.loop(hours=12.0)
    async def load_wars(self):
        await self.bot.wait_until_ready()
        try:
            query = """SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL"""
            tags = [n[0] for n in await self.bot.db.fetch(query)]
            log.info("loading %s wars", len(tags))
            now = datetime.datetime.utcnow()

            maybe_load = []
            async for war in self.bot.coc_events.get_clan_wars(tags):
                if not (war and war.end_time):
                    log.info("skipping war %s, clan_tag %s", war, war.clan_tag)
                    continue
                if war.clan_tag in self.war_tasks:
                    continue
                if war.end_time.time > now:
                    log.info("creating war task for %s clan tag", war.clan_tag)
                    self.war_tasks[war.clan_tag] = self.bot.loop.create_task(self.sleep_for_war_end(war))
                else:
                    log.info("running end of war things for %s clan tag", war.clan_tag)
                    query = """SELECT MAX(attack_order) as max FROM war_attacks WHERE prep_start_time = $1 AND
                    clan_tag = $2"""
                    fetch = await self.bot.db.fetch(query, war.preparation_start_time.time, war.clan_tag)
                    if len(war.clan.attacks) > len(fetch):
                        maybe_load.append((war, fetch))

            attacks_to_load = []
            missed_attacks = []
            records = []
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
                    }
                    for member in war.clan.members
                    if len(member.attacks) != max_attacks
                )

                records.append(
                    {
                        "clan_tag": war.clan_tag,
                        "opponent_tag": war.opponent.tag,
                        "end_time": war.end_time.time.isoformat(),
                    }
                )

            query = """INSERT INTO war_attacks (clan_tag, opponent_tag, prep_start_time, player_tag, defender_tag,
                       attack_order, stars, destruction) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time,
                       x.player_tag, x.defender_tag, x.attack_order, x.stars, x.destruction FROM
                       jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, opponent_tag TEXT, prep_start_time TIMESTAMP,
                       player_tag TEXT, defender_tag TEXT, attack_order INTEGER, stars INTEGER, destruction DECIMAL)
                    """
            await self.bot.db.execute(query, attacks_to_load)

            query = """INSERT INTO war_missed_attacks (clan_tag, opponent_tag, prep_start_time, player_tag,
                       attacks_missed) SELECT x.clan_tag, x.opponent_tag, x.prep_start_time, x.player_tag,
                       x.attacks_missed FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, opponent_tag TEXT,
                       prep_start_time TIMESTAMP, player_tag TEXT, attacks_missed INTEGER) ON CONFLICT
                       (prep_start_time, clan_tag, player_tag) DO NOTHING RETURNING 1
                    """
            result = await self.bot.db.fetch(query, missed_attacks)

            query = """INSERT INTO war_records (clan_tag, opponent_tag, end_time) SELECT x.clan_tag, x.opponent_tag,
                       x.end_time FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, opponent_tag TEXT,
                       end_time TIMESTAMP) ON CONFLICT (clan_tag, opponent_tag, end_time) DO NOTHING
                    """
            await self.bot.db.execute(query, records)
            log.info("saving %s missed attacks for %s clan because war ended.", len(result), len(tags))
        except Exception as exc:
            log.exception("failed to run war syncer.", exc)


def setup(bot):
    bot.add_cog(WarSyncer(bot))
