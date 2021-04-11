import asyncio
import datetime
import json
import logging
import re
import traceback

import aiohttp
import asyncpg
import coc
import discord
import pytz
import sentry_sdk

try:
    # noinspection PyUnresolvedReferences
    import uvloop
except ImportError:
    pass
else:
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord.ext import commands

import secrets
from cogs.utils.error_handler import error_handler, discord_event_error
from cogs.utils import context

sentry_sdk.init(secrets.sentry_key, traces_sample_rate=1.0)

logging.getLogger('discord').setLevel(logging.INFO)
logging.getLogger('discord.http').setLevel(logging.WARNING)
logging.getLogger('discord.state').setLevel(logging.WARNING)
logging.getLogger('websockets.protocol').setLevel(logging.WARNING)
logging.getLogger('coc').setLevel(logging.INFO)
logging.getLogger('coc.events').setLevel(logging.INFO)
logging.getLogger('coc.http').setLevel(logging.INFO)
log = logging.getLogger()
log.setLevel(logging.INFO)
dt_fmt = '%d-%m-%Y %H:%M:%S'
fmt = logging.Formatter('[{asctime}] [{levelname:<7}] {name}: {message}', dt_fmt, style='{')
handler = logging.FileHandler(filename='clash_freak.log', encoding='utf-8', mode='w')
handler.setLevel(logging.INFO)
handler.setFormatter(fmt)
log.addHandler(handler)

initial_extensions = ['cogs.admin',
                      'cogs.background_management',
                      'cogs.boards_syncer',
                      'cogs.bot_events',
                      'cogs.clan',
                      'cogs.config',
                      'cogs.cwl',
                      'cogs.cwl_war_events',
                      'cogs.data_syncer',
                      'cogs.experiment',
                      'cogs.games',
                      'cogs.help',
                      'cogs.last_online',
                      'cogs.misc',
                      'cogs.player',
                      'cogs.profile',
                      'cogs.start_commands',
                      'cogs.stats',
                      'cogs.stop_commands',
                      'cogs.war',
                      'cogs.war_events']


async def setup_db():
    def _encode_jsonb(value):
        return json.dumps(value)

    def _decode_jsonb(value):
        return json.loads(value)

    async def init(con):
        await con.set_type_codec('jsonb', schema='pg_catalog', encoder=_encode_jsonb, decoder=_decode_jsonb,
                                 format='text')

    return await asyncpg.create_pool(secrets.postgres_uri, max_size=20, init=init)


if secrets.live is False:
    initial_extensions.extend(["cogs.experiment", "cogs.cwl_war_events"])
else:
    if datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%d") in ['01', '02', '03', '04']:
        initial_extensions.append('cogs.cwl_war_events')
    elif datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%d") in ['23', '24', '25', '26', '27']:
        initial_extensions.append('cogs.games')

default_prefix = secrets.prefix
bot_token = secrets.bot_token
database = secrets.postgres_uri

coc_client = coc.login(secrets.coc_email, secrets.def_password, key_names=secrets.coc_client_name,
                       key_count=5, throttle_limit=40, throttler=coc.BatchThrottler, cache_max_size=1000)

coc_last_online = coc.login(secrets.last_online_email, secrets.def_password, client=coc.EventsClient,
                            key_names=secrets.coc_last_online_name,
                            key_count=3, throttle_limit=20, throttler=coc.BatchThrottler, cache_max_size=None)

coc_client_events = coc.login(secrets.coc_email, secrets.def_password, client=coc.EventsClient,
                              key_names=secrets.coc_client_events_name, key_count=2, throttle_limit=20,
                              throttler=coc.BatchThrottler,
                              cache_max_size=None)

coc_client_imp = coc.login(secrets.coc_email, secrets.def_password, client=coc.EventsClient,
                           key_names=secrets.coc_client_imp_name, key_count=3, throttle_limit=30,
                           throttler=coc.BatchThrottler,
                           cache_max_size=None)
coc_war = coc.login(secrets.war_email, secrets.def_password, client=coc.EventsClient,
                    key_names=secrets.coc_war_name, key_count=3, throttle_limit=30, throttler=coc.BatchThrottler,
                    cache_max_size=None)

coc_donations = coc.login(secrets.donation_email, secrets.def_password, client=coc.EventsClient,
                          key_names=secrets.coc_donation_name, key_count=3, throttle_limit=40,
                          throttler=coc.BatchThrottler, cache_max_size=None)

intents = discord.Intents.none()
intents.guilds = True
intents.guild_messages = True
intents.guild_reactions = True
intents.members = True
intents.emojis = True


async def get_prefix(bot, message):
    if default_prefix:
        return default_prefix

    prefix = bot.prefixes.get(message.guild.id, "+")

    return commands.when_mentioned_or(prefix)(bot, message)


class ClashFreak(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=get_prefix, intents=intents, case_insensitive=True,
                         help_command=None, cached_messages=False, chunk_guilds_at_startup=False
                         )
        self.version = "v1.5.5"
        self.client_id = secrets.client_id
        self.owner_ids = {554882868091027456, 753235286066200596}

        self.prefixes = dict()
        self.disable = list()
        self.blacklisted = list()
        self.blacklisted_guilds = list()
        self.ready = False

        self.coc = coc_client
        self.coc_events = coc_client_events
        self.coc_events_imp = coc_client_imp
        self.coc_last_online = coc_last_online
        self.coc_war = coc_war
        self.coc_donation = coc_donations

        self.clan_games_tags = list()
        self.last_online_tags = list()
        self.clan_member_logs_tags = list()
        self.war_tags = list()
        self.clan_donation_tags = list()

        self.scheduler = AsyncIOScheduler()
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
        if message.author.id in self.blacklisted:
            return

        commands_check = (datetime.datetime.utcnow() - message.author.created_at).total_seconds()
        check = commands_check // 60

        if message.author.bot:
            return
        if message.author.id in self.blacklisted:
            return

        if message.content == f"{self.prefixes.get(message.guild.id, '+')}enable" and message.channel.id \
                in self.disable:
            await self.process_commands(message)

        if message.channel.id in self.disable:
            return
        elif re.match(f"^<@!?{self.user.id}>", message.content) and len(message.content) == len(f"<@!{self.user.id}>"):
            try:
                embed = discord.Embed(
                    description=f"Hello {message.author.mention}!\n"
                                f"My Prefix for this server is **`{self.prefixes.get(message.guild.id, '+')}`**. "
                                f"Run **`{self.prefixes.get(message.guild.id, '+')}help`** to see my commands.\n"
                                f"**[Support Server](https://discord.gg/VmK3hQmysq)**",
                    colour=0x1faaea)
                await message.channel.send(embed=embed)
            except discord.errors.Forbidden:
                pass

        if check >= 30:
            await self.process_commands(message)
        elif message.content.startswith(f"{self.prefixes.get(message.guild.id, '+')}"):
            try:
                embed = discord.Embed(
                    description=f"Hello {message.author.mention} Seems that you are new to Discord!\n"
                                f"Please wait for at least 30 minutes before using my commands. Thank you!",
                    colour=0x1faaea)
                await message.channel.send(embed=embed)
            except discord.errors.Forbidden:
                pass

    async def process_commands(self, message):
        ctx = await self.get_context(message, cls=context.Context)

        async with ctx.acquire():
            await self.invoke(ctx)

    async def on_command_error(self, context, exception):
        try:
            return await error_handler(context, exception)
        except Exception as exc:
            log.exception('exception when logging command error', exc_info=exc)

    async def on_error(self, event_method, *args, **kwargs):
        return await discord_event_error(self, event_method, *args, **kwargs)

    @classmethod
    async def setup(cls):
        bot = cls()
        bot.error_webhook = discord.Webhook.partial(id=secrets.error_hook_id,
                                                    token=secrets.error_hook_token,
                                                    adapter=discord.AsyncWebhookAdapter
                                                    (session=bot.session))
        try:
            bot.db = await setup_db()
            query = "SELECT channel_id FROM disabled_channels"
            fetch = await bot.db.fetch(query)
            bot.disable = [n[0] for n in fetch]

            query = "SELECT guild_id, guild_prefix FROM guilds_prefix WHERE guild_prefix is not null "
            fetch = await bot.db.fetch(query)
            bot.prefixes = {n["guild_id"]: n["guild_prefix"] for n in fetch}

            query = 'SELECT user_id from blacklisted_users'
            fetch = await bot.db.fetch(query)
            bot.blacklisted = [n[0] for n in fetch]

            query = 'SELECT guild_id from blacklisted_guilds'
            fetch = await bot.db.fetch(query)
            bot.blacklisted_guilds = [n[0] for n in fetch]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_last_online_board""")
            bot.last_online_tags = [n[0] for n in query]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_member_log WHERE channel_id IS NOT NULL""")
            bot.clan_member_logs_tags = [n[0] for n in query]

            query_clan_games = await bot.db.fetch(
                """SELECT clan_tag FROM clan_cg_board WHERE channel_id IS NOT NULL""")
            bot.clan_games_tags = [n[0] for n in query_clan_games]

            query_war_update_tags = await bot.db.fetch(
                """SELECT clan_tag FROM clan_war_feed WHERE update IS TRUE AND channel_id IS NOT NULL""")
            bot.war_tags = [n[0] for n in query_war_update_tags]

            query = await bot.db.fetch("SELECT clan_tag FROM clan_donation_logs WHERE toggle IS TRUE")
            bot.clan_donation_tags = [n[0] for n in query]

            for extension in initial_extensions:
                try:
                    bot.load_extension(extension)
                    log.info(f'Loaded {extension}')
                except Exception as error:
                    traceback.print_exc(error)
            await bot.start(bot_token, reconnect=True)
        except KeyboardInterrupt:
            await bot.close()


if __name__ == '__main__':
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(ClashFreak.setup())
    except Exception as e:
        traceback.print_exc(e)
