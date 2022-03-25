import asyncio
import contextlib
import json
import logging
from typing import List

import asyncpg
import coc
import coloredlogs
from coc.enums import UNRANKED_LEAGUE_DATA
from coc.miscmodels import try_enum

import config
from bot_logging.logging import WebhookHandler
from core import ClashFreak

try:
    import uvloop  # type: ignore
except ImportError:
    pass
else:
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())


class CustomClanMember(coc.ClanMember):
    def __init__(self, data, client):
        self._client = client
        self._from_data(data)

    def _from_data(self, data):
        self.tag = data["tag"]
        self.name = data["name"]
        self.role = data.get("role") and coc.Role(value=data["role"])
        self.donations = data["donations"]
        self.received = data["donationsReceived"]
        self.trophies = data["trophies"]
        self.versus_trophies = data["versusTrophies"]
        self.league = try_enum(coc.League, data=data.get("league") or UNRANKED_LEAGUE_DATA, client=self._client)


class CustomClan(coc.Clan):
    def _from_data(self, data: dict) -> None:
        client = self._client
        self._members = {m["tag"]: CustomClanMember(data=m, client=client) for m in data.get("memberList", [])}

    @coc.utils.cached_property("_cs_members")
    def members(self):
        return list(self._members.values())  # type: ignore


coc_client = coc.login(
    config.coc_email,
    config.def_password,
    key_names=config.coc_client_name,
    key_count=5,
    throttle_limit=40,
    throttler=coc.BatchThrottler,
    cache_max_size=100,
)

coc_last_online = coc.login(
    config.last_online_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_last_online_name,
    key_count=3,
    throttle_limit=20,
    throttler=coc.BatchThrottler,
    cache_max_size=100,
)


coc_client_events = coc.login(
    config.coc_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_client_events_name,
    key_count=2,
    throttle_limit=20,
    throttler=coc.BatchThrottler,
    cache_max_size=None,
)

coc_client_imp = coc.login(
    config.coc_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_client_imp_name,
    key_count=3,
    throttle_limit=20,
    throttler=coc.BatchThrottler,
    cache_max_size=100,
)
coc_war = coc.login(
    config.war_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_war_name,
    key_count=3,
    throttle_limit=30,
    throttler=coc.BatchThrottler,
    cache_max_size=100,
)

coc_donations = coc.login(
    config.donation_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_donation_name,
    key_count=3,
    throttle_limit=20,
    throttler=coc.BatchThrottler,
    cache_max_size=None,
)

coc_last_online.clan_cls = CustomClan  # type: ignore
coc_client_events.clan_cls = CustomClan  # type: ignore
coc_donations.clan_cls = CustomClan  # type: ignore


class DatabasePool:
    @staticmethod
    async def setup_database():
        def _encode_jsonb(value):
            return json.dumps(value)

        def _decode_jsonb(value):
            return json.loads(value)

        async def init(con):
            await con.set_type_codec(
                "jsonb",
                schema="pg_catalog",
                encoder=_encode_jsonb,
                decoder=_decode_jsonb,
                format="text",
            )

        kwargs = {
            "command_timeout": 60,
            "max_size": 10,
            "min_size": 10,
            "init": init,
            "loop": asyncio.get_event_loop(),
        }
        return await asyncpg.create_pool(config.postgres_uri, **kwargs)


class Cache:
    def __init__(self, database_pool):
        self.pool = database_pool

    @property
    async def disabled_channels(self) -> List[int]:
        query = """SELECT channel_id FROM disabled_channels"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def banned_users(self) -> List[int]:
        query = """SELECT user_id from blacklisted_users"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def banned_guilds(self) -> List[int]:
        query = """SELECT guild_id from blacklisted_guilds"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def don_board_tags(self) -> List[int]:
        query = """SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def last_online_tags(self) -> List[str]:
        query = """SELECT clan_tag FROM clan_last_online_board"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def clan_log_tags(self) -> List[str]:
        query = """SELECT clan_tag FROM clan_member_log WHERE channel_id IS NOT NULL"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def clan_games_tags(self) -> List[str]:
        query = """SELECT clan_tag FROM clan_cg_board WHERE channel_id IS NOT NULL"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]

    @property
    async def clan_donation_tags(self) -> List[str]:
        query = """SELECT clan_tag FROM clan_donation_logs WHERE toggle IS TRUE"""
        fetch = await self.pool.fetch(query)
        return [n[0] for n in fetch]


@contextlib.contextmanager
def setup_log():
    logging.getLogger("discord").setLevel(logging.INFO)
    logging.getLogger("discord.http").setLevel(logging.WARNING)
    logging.getLogger("discord.state").setLevel(logging.WARNING)
    logging.getLogger("websockets.protocol").setLevel(logging.WARNING)
    logging.getLogger("coc").setLevel(logging.ERROR)
    logging.getLogger("coc.events").setLevel(logging.ERROR)
    logging.getLogger("coc.http").setLevel(logging.ERROR)
    logging.getLogger("matplotlib").setLevel(logging.ERROR)
    logging.getLogger("matplotlib.category").setLevel(logging.ERROR)

    global_log = logging.getLogger()
    global_log.setLevel(logging.INFO)
    dt_fmt = "%d-%m-%Y %H:%M:%S"
    fmt = logging.Formatter("[{asctime}] [{levelname:<7}] {name}: {message}", dt_fmt, style="{")
    handler = logging.FileHandler(filename="ClashFreak.log", encoding="utf-8", mode="w")
    handler.setLevel(logging.INFO)
    handler.setFormatter(fmt)
    global_log.addHandler(handler)

    if config.live is True:
        handler = WebhookHandler(config.log_url)
        global_log.addHandler(handler)
    else:
        #     global_log.addHandler(logging.StreamHandler())
        level_styles = {
            "critical": {"bold": True, "color": "red"},
            "debug": {"color": "green"},
            "error": {"bold": True, "color": "red"},
            "info": {"color": 209},
            "notice": {"color": "magenta"},
            "spam": {"color": "green", "faint": True},
            "success": {"bold": True, "color": "green"},
            "verbose": {"color": "blue"},
            "warning": {"bold": True, "color": "yellow"},
        }
        field_styles = {
            "asctime": {"color": "green", "bright": True},
            "hostname": {"color": "magenta"},
            "levelname": {"bold": True, "color": 39},
            "name": {"color": 44, "bright": True},
            "programname": {"color": "cyan"},
            "username": {"color": "yellow"},
        }
        coloredlogs.install(
            level="INFO",
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            level_styles=level_styles,
            datefmt=dt_fmt,
            field_styles=field_styles,
        )
    yield


async def run_bot():
    try:
        database = await DatabasePool.setup_database()
        print("Database connection established successfully!")
    except Exception:
        print("Failed to establish the database connection. Exiting!")
        return

    cache = Cache(database)
    kwargs = {
        "db": database,
        "clash_client": coc_client,
        "coc_war": coc_war,
        "coc_donation": coc_donations,
        "coc_events_imp": coc_client_imp,
        "coc_last_online": coc_last_online,
        "coc_events": coc_client_events,
        "disable": await cache.disabled_channels,
        "blacklisted": await cache.banned_users,
        "blacklisted_guilds": await cache.banned_guilds,
        "clan_games_tags": await cache.clan_games_tags,
        "last_online_tags": await cache.last_online_tags,
        "clan_donation_tags": await cache.clan_donation_tags,
        "donation_board_tags": await cache.don_board_tags,
        "clan_member_logs_tags": await cache.clan_log_tags,
    }
    bot = ClashFreak(**kwargs)
    await bot.run(config.bot_token)


async def main():
    try:
        with setup_log():
            await run_bot()
    except Exception as e:
        print(f"Error occurred while starting the bot. {e}")
    finally:
        print("Closing the bot")


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
