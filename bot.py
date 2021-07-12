import asyncio
import datetime
import json
import logging
import traceback

import aiohttp
import asyncpg
import coc
import discord
import pytz
import sentry_sdk
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord.ext import commands

import config
from bot_logging.logging import WebhookHandler
from cogs.utils import context
from cogs.utils.error_handler import discord_event_error, error_handler

try:
    import uvloop  # type: ignore
except ImportError:
    pass
else:
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

sentry_sdk.init(
    config.sentry_key, traces_sample_rate=1.0, ignore_errors=[KeyboardInterrupt]
)
log = logging.getLogger(__name__)
initial_extensions = [
    'cogs.activity',
    'cogs.admin',
    'cogs.background_management',
    'cogs.boards_syncer',
    'cogs.bot_events',
    'cogs.clan',
    'cogs.config_',
    'cogs.cwl',
    # 'cogs.cwl_war_events',
    'cogs.data_syncer',
    'cogs.games',
    'cogs.last_online',
    'cogs.misc',
    'cogs.player',
    'cogs.profile',
    'cogs.start_commands',
    'cogs.stats',
    'cogs.stop_commands',
    'cogs.war',
    'cogs.war_events',
    'cogs.tournament',
]


async def setup_db():
    def _encode_jsonb(value):
        return json.dumps(value)

    def _decode_jsonb(value):
        return json.loads(value)

    async def init(con):
        await con.set_type_codec(
            'jsonb',
            schema='pg_catalog',
            encoder=_encode_jsonb,
            decoder=_decode_jsonb,
            format='text',
        )

    kwargs = {
        'command_timeout': 60,
        'max_size': 20,
        'min_size': 20,
        'init': init,
        'loop': asyncio.get_event_loop(),
    }
    return await asyncpg.create_pool(config.postgres_uri, **kwargs)


default_prefix = config.prefix
bot_token = config.bot_token
database = config.postgres_uri

coc_client = coc.login(
    config.coc_email,
    config.def_password,
    key_names=config.coc_client_name,
    key_count=5,
    throttle_limit=40,
    throttler=coc.BatchThrottler,
)

coc_last_online = coc.login(
    config.last_online_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_last_online_name,
    key_count=3,
    throttle_limit=20,
    throttler=coc.BatchThrottler,
    cache_max_size=None,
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
    cache_max_size=None,
)
coc_war = coc.login(
    config.war_email,
    config.def_password,
    client=coc.EventsClient,
    key_names=config.coc_war_name,
    key_count=3,
    throttle_limit=30,
    throttler=coc.BatchThrottler,
    cache_max_size=None,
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

intents = discord.Intents.none()
intents.guilds = True
intents.guild_messages = True
intents.guild_reactions = True
intents.members = True
intents.emojis = True


def _prefix_callable(bot, msg):
    user_id = bot.user.id
    prefix = [f'<@!{user_id}> ', f'<@{user_id}>']
    if config.prefix is None:
        prefix.extend([bot.prefixes.get(msg.guild.id, '+')])
    else:
        prefix.extend([bot.prefixes.get(msg.guild.id, '++')])
    return prefix


class ClashFreak(commands.Bot):
    def __init__(self):
        allowed_mentions = discord.AllowedMentions(
            roles=True, everyone=False, users=True
        )
        super().__init__(
            command_prefix=_prefix_callable,
            case_insensitive=True,
            cached_messages=False,
            chunk_guilds_at_startup=False,
            heartbeat_timeout=150.0,
            strip_after_prefix=True,
            activity=discord.Game(name='+help'),
            allowed_mentions=allowed_mentions,
            intents=intents,
        )

        self.version = 'v3.0'
        self.client_id = config.client_id
        self.owner_ids = (554882868091027456, 753235286066200596)

        self.disable = []
        self.ready = False
        self.prefixes = {}
        self.blacklisted = []
        self.socket_stats = {}
        self.maintenance = False
        self.blacklisted_guilds = []

        self.coc = coc_client
        self.coc_war = coc_war
        self.coc_donation = coc_donations
        self.coc_events = coc_client_events
        self.coc_events_imp = coc_client_imp
        self.coc_last_online = coc_last_online

        self.clan_games_tags = []
        self.last_online_tags = []
        self.clan_donation_tags = []
        self.donation_board_tags = []
        self.clan_member_logs_tags = []

        self.scheduler = AsyncIOScheduler()
        self.time_zone = pytz.timezone('Asia/Kolkata')
        self.start_time = datetime.datetime.utcnow()
        self.session = aiohttp.ClientSession(loop=self.loop)

    async def on_ready(self):
        if self.ready:
            return

        self.ready = True
        self.scheduler.start()

        print(f'Started successfully. Current latency is {self.latency * 1000}ms')

    @staticmethod
    async def get_or_fetch_member(guild, member_id):
        member = guild.get_member(member_id)
        if member is not None:
            return member
        members = await guild.query_members(limit=1, user_ids=[member_id], cache=True)
        if not members:
            return None
        return members[0]

    async def on_message(self, message):
        if message.author.bot:
            return
        await self.process_commands(message)

    async def process_commands(self, message):
        ctx = await self.get_context(message, cls=context.Context)

        if ctx.author.id in self.blacklisted:
            return

        if message.channel.id in self.disable:
            try:
                if ctx.command.qualified_name == 'enable':
                    await ctx.command.invoke(ctx)
                return
            except AttributeError:
                return

        if ctx.command is None:
            if message.reference is None and self.user in message.mentions:
                try:
                    await ctx.send(
                        f"My Prefix for this server is `{self.prefixes.get(message.guild.id, '+')}`. "
                        f"Run **`{self.prefixes.get(message.guild.id, '+')}help`** to see my commands."
                    )
                except discord.HTTPException:
                    return
            return

        async with ctx.acquire():
            await self.invoke(ctx)

    async def on_command_error(self, ctx, exception):
        try:
            return await error_handler(ctx, exception)
        except Exception as exc:
            log.exception('exception when logging command error', exc_info=exc)

    async def on_error(self, event_method, *args, **kwargs):
        return await discord_event_error(self, event_method, *args, **kwargs)

    async def close(self):
        await super().close()
        await self.session.close()

    @classmethod
    async def setup(cls):
        bot = cls()
        # setup_logging(bot)
        bot.error_webhook = discord.Webhook.partial(
            id=config.error_hook_id,
            token=config.error_hook_token,
            adapter=discord.AsyncWebhookAdapter(session=bot.session),
        )
        try:
            bot.db = await setup_db()
            query = 'SELECT channel_id FROM disabled_channels'
            fetch = await bot.db.fetch(query)
            bot.disable = [n[0] for n in fetch]

            query = 'SELECT guild_id, guild_prefix FROM guilds_config WHERE guild_prefix is not null '
            fetch = await bot.db.fetch(query)
            bot.prefixes = {n['guild_id']: n['guild_prefix'] for n in fetch}

            query = 'SELECT user_id from blacklisted_users'
            fetch = await bot.db.fetch(query)
            bot.blacklisted = [n[0] for n in fetch]

            query = 'SELECT guild_id from blacklisted_guilds'
            fetch = await bot.db.fetch(query)
            bot.blacklisted_guilds = [n[0] for n in fetch]

            query = (
                'SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL'
            )
            fetch = await bot.db.fetch(query)
            bot.donation_board_tags = [n[0] for n in fetch]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_last_online_board"""
            )
            bot.last_online_tags = [n[0] for n in query]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_member_log WHERE channel_id IS NOT NULL"""
            )
            bot.clan_member_logs_tags = [n[0] for n in query]

            query_clan_games = await bot.db.fetch(
                """SELECT clan_tag FROM clan_cg_board WHERE channel_id IS NOT NULL"""
            )
            bot.clan_games_tags = [n[0] for n in query_clan_games]

            query = await bot.db.fetch(
                'SELECT clan_tag FROM clan_donation_logs WHERE toggle IS TRUE'
            )
            bot.clan_donation_tags = [n[0] for n in query]
            for extension in initial_extensions:
                try:
                    bot.load_extension(extension)
                except Exception as error:
                    print(error)
                    traceback.print_exc()
            await bot.start(bot_token, reconnect=True)
        except KeyboardInterrupt:
            await bot.close()

    logging.getLogger('discord').setLevel(logging.INFO)
    logging.getLogger('discord.http').setLevel(logging.WARNING)
    logging.getLogger('discord.state').setLevel(logging.WARNING)
    logging.getLogger('websockets.protocol').setLevel(logging.WARNING)
    logging.getLogger('coc').setLevel(logging.INFO)
    logging.getLogger('coc.events').setLevel(logging.INFO)
    logging.getLogger('coc.http').setLevel(logging.INFO)

    global_log = logging.getLogger()
    global_log.setLevel(logging.INFO)
    dt_fmt = '%d-%m-%Y %H:%M:%S'
    fmt = logging.Formatter('[{asctime}] [{levelname:<7}] {name}: {message}', dt_fmt, style='{')
    handler = logging.FileHandler(filename='ClashFreak.log', encoding='utf-8', mode='w')
    handler.setLevel(logging.INFO)
    handler.setFormatter(fmt)
    global_log.addHandler(handler)

    if config.live is True:
        handler = WebhookHandler(config.log_url)
        global_log.addHandler(handler)

    # global_log.addHandler(logging.StreamHandler()) Remove comment and it will posts the logs in your console too


if __name__ == '__main__':
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(ClashFreak.setup())
    except Exception:
        traceback.print_exc()
