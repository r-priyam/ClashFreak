import re
import coc
import pytz
import asyncio
import aiohttp
import discord
import secrets
import datetime
import sentry_sdk
import traceback
from discord.ext import commands
from cogs.utils.database import DataBase
from apscheduler.schedulers.asyncio import AsyncIOScheduler

IST = pytz.timezone('Asia/Kolkata')

sentry_sdk.init(secrets.sentrykey, traces_sample_rate=1.0)

initial_extensions = [
        "cogs.admin",
        "cogs.config",
        "cogs.bot_events",
        "cogs.cwl",
        "cogs.clan",
        "cogs.player",
        "cogs.misc",
        "cogs.profile",
        "cogs.war",
        "cogs.tasks",
        "cogs.help",
        "cogs.log_commands",
        "cogs.error_handler",
        "cogs.last_online",
    ]

if secrets.live is False:
    initial_extensions.append("cogs.experiment")
else:
    if datetime.datetime.now(IST).strftime("%d") in ['23', '24', '25', '26', '27']:
        initial_extensions.append('cogs.games')

if secrets.live is False:
    default_prefix = "++"
    bot_token = secrets.bot_tokent
    database = secrets.postgrestest

    coc_client = coc.login(secrets.coc_email_test,
                           secrets.coc_password_test,
                           client=coc.Client,
                           key_names="ClashFreakTestCC",
                           key_count=5,
                           throttle_limit=40,
                           throttler=coc.BatchThrottler,
                           cache_max_size=None)

    coc_last_online = coc.login("roypriyam7991@gmail.com",
                                'priyamroy@29',
                                client=coc.EventsClient,
                                key_names="CLashFreakLastOnlineTest",
                                key_count=3,
                                throttle_limit=20,
                                throttler=coc.BatchThrottler,
                                cache_max_size=None)

    coc_client_events = coc.login(secrets.coc_email_test,
                                  secrets.coc_password_test,
                                  client=coc.EventsClient,
                                  key_names="CLashFreakTestCC",
                                  key_count=2,
                                  throttle_limit=20,
                                  throttler=coc.BatchThrottler,
                                  cache_max_size=None)

    coc_client_imp = coc.login(secrets.coc_email_test,
                               secrets.coc_password_test,
                               client=coc.EventsClient,
                               key_names="CLashFreakTestCC",
                               key_count=3,
                               throttle_limit=30,
                               throttler=coc.BatchThrottler,
                               cache_max_size=None)

else:
    default_prefix = None
    bot_token = secrets.bot_tokenl
    database = secrets.postgreslive

    coc_client = coc.login(secrets.coc_email_live,
                           secrets.coc_password_live,
                           client=coc.Client,
                           key_names="ClashFreak",
                           key_count=5,
                           throttle_limit=40,
                           throttler=coc.BatchThrottler
                           )

    coc_client_events = coc.login(secrets.coc_email_live,
                                  secrets.coc_password_live,
                                  client=coc.EventsClient,
                                  key_names="CLashFreak",
                                  key_count=2,
                                  throttle_limit=20,
                                  throttler=coc.BatchThrottler,
                                  cache_max_size=None)

    coc_last_online = coc.login("roypriyam7991@gmail.com",
                                'priyamroy@29',
                                client=coc.EventsClient,
                                key_names="CLashFreakLastOnline",
                                key_count=3,
                                throttle_limit=20,
                                throttler=coc.BatchThrottler,
                                cache_max_size=None)

    coc_client_imp = coc.login(secrets.coc_email_live,
                               secrets.coc_password_live,
                               client=coc.EventsClient,
                               key_names="CLashFreak",
                               key_count=3,
                               throttle_limit=30,
                               throttler=coc.BatchThrottler,
                               cache_max_size=None)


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


class ClashFreak(commands.AutoShardedBot):
    def __init__(self):
        super().__init__(command_prefix=get_prefix,
                         case_insensitive=True,
                         intents=intents,
                         chunk_guilds_at_startup=False
                         )

        self.prefixes = dict()
        self.disable = list()
        self.current_queue = dict()
        self.clan_games_tags = list()
        self.last_online_tags = list()
        self.verified_tags = dict()
        self.blacklisted = list()
        self.blacklisted_guild = list()
        self.clan_member_logs_tags = list()
        self.version = "v1.5"
        self.coc = coc_client
        self.coc_events = coc_client_events
        self.coc_events_imp = coc_client_imp
        self.coc_last_online = coc_last_online
        self.remove_command('help')
        self.scheduler = AsyncIOScheduler()
        self.owner_ids = {554882868091027456, 753235286066200596}
        self.client_id = secrets.client_id
        self.connect_time = datetime.datetime.utcnow()
        self.session = aiohttp.ClientSession(loop=self.loop)

    async def on_connect(self):
        self.db = await DataBase.create_pool(bot=self, uri=database, loop=self.loop)

    async def on_ready(self):
        self.scheduler.start()
        await self.banned_users()
        await self.init_prefixes()
        await self.clan_logs_tags()
        await self.clan_games_tag()
        await self.disable_channels()
        await self.init_verified_tags()
        await self.clan_last_online_tags()
        self.start_time = datetime.datetime.utcnow()
        for extension in initial_extensions:
            try:
                self.load_extension(extension)
                print(f'{extension} is ready')
            except Exception:
                traceback.print_exc()
        e = discord.Embed(description=f'Successfully logged in as {self.user}\nSharded to {len(self.guilds)} guilds',
                          colour=0x33cc33, timestamp=datetime.datetime.utcnow())
        await self.get_channel(787328467112296448).send(embed=e)
        print(f'Successfully logged in!\nSharded to {len(self.guilds)} guilds')

    async def on_shard_ready(self, shard_id):
        await self.wait_until_ready()
        e = discord.Embed(description=f'Shard ID {shard_id} is ready',
                          colour=0xffff33, timestamp=datetime.datetime.utcnow())
        await self.get_channel(787328467112296448).send(embed=e)

    async def on_shard_connect(self, shard_id):
        await self.wait_until_ready()
        e = discord.Embed(description=f'Shard ID {shard_id} connected',
                          colour=0x33cc33, timestamp=datetime.datetime.utcnow())
        await self.get_channel(787328467112296448).send(embed=e)

    async def on_shard_resumed(self, shard_id):
        await self.wait_until_ready()
        e = discord.Embed(description=f'Shard ID {shard_id} has resumed',
                          colour=0xffff33, timestamp=datetime.datetime.utcnow())
        await self.get_channel(787328467112296448).send(embed=e)

    async def on_shard_disconnect(self, shard_id):
        await self.wait_until_ready()
        e = discord.Embed(description=f'Shard ID {shard_id} disconnected',
                          colour=0xff0000, timestamp=datetime.datetime.utcnow())
        await self.get_channel(787328467112296448).send(embed=e)

    async def on_message(self, message):
        commands_check = (datetime.datetime.utcnow() - message.author.created_at).total_seconds()
        check = commands_check // 60
        if message.author.bot:
            return
        if message.author.id in self.blacklisted:
            return

        if message.content == f"{self.prefixes.get(message.guild.id, '+')}enable" and message.channel.id in self.disable:
            await self.process_commands(message)

        if message.channel.id in self.disable:
            return
        elif re.match(f"^<@!?{self.user.id}>", message.content):
            try:
                e = discord.Embed(description=f"Hello {message.author.mention}!\n"
                                              f"Please run `{self.prefixes.get(message.guild.id, '+')}help` to see my commands. "
                                              f"My Prefix for this guild is `{self.prefixes.get(message.guild.id, '+')}`. I am still under development so if "
                                              f"you see something wrong then please report it at [Support Server](https://discord.gg/VmK3hQmysq)", colour=0x1faaea)
                await message.channel.send(embed=e)
            except discord.errors.Forbidden:
                return

        if check >= 30:
            await self.process_commands(message)
        elif message.content.startswith(f"{self.prefixes.get(message.guild.id, '+')}"):
            try:
                e = discord.Embed(description=f"Hello {message.author.mention} Seems that you are new to Discord!\n"
                                              f"Please wait for at least 30 minutes before using my commands. Thank you!", colour=0x1faaea)
                await message.channel.send(embed=e)
            except discord.errors.Forbidden:
                return

    async def disable_channels(self):
        query = "SELECT channel_id FROM disabled_channels"
        fetch = await self.db.fetch(query)
        self.disable = [n[0] for n in fetch]

    async def init_prefixes(self):
        query = "SELECT guild_id, guild_prefix FROM guilds_prefix WHERE guild_prefix is not null "
        fetch = await self.db.fetch(query)
        self.prefixes = {n["guild_id"]: n["guild_prefix"] for n in fetch}

    async def init_verified_tags(self):
        query = 'SELECT guild_id, clan_tag, state FROM clan_ver_conf WHERE state IS NOT NULL'
        fetch = await self.db.fetch(query)
        self.verified_tags = {n['clan_tag']: {"guild_id": n['guild_id'], "verified": n["state"]} for n in fetch}

    async def banned_users(self):
        query = 'SELECT user_id from blacklisted_users'
        fetch = await self.db.fetch(query)
        self.blacklisted = [n[0] for n in fetch]

    async def clan_last_online_tags(self):
        query = await self.db.fetch("""SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.last_online_tags = [n[0] for n in query]
        print('Fetched all the tags for Last Online')

    async def clan_logs_tags(self):
        query = await self.db.fetch("""SELECT clan_tag FROM clan_member_log WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.clan_member_logs_tags = [n[0] for n in query]
        print('Fetched all the tags for Clan Logs')

    async def clan_games_tag(self):
        query_clan_games = await self.db.fetch("""SELECT clan_tag FROM clan_cg_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.clan_games_tags = [n[0] for n in query_clan_games]
        print('Fetched all the tags for Clan Games')

    @classmethod
    async def setup(cls):
        bot = cls()
        try:
            await bot.start(bot_token, reconnect=True)
        except KeyboardInterrupt:
            await bot.close()


if __name__ == '__main__':
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(ClashFreak.setup())
    except Exception:
        traceback.print_exc()
