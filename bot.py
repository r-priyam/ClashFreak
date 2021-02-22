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
# from AntiSpam import AntiSpamHandler, AntiSpamTracker

IST = pytz.timezone('Asia/Kolkata')

sentry_sdk.init(secrets.sentry_key, traces_sample_rate=1.0)

initial_extensions = [
    "admin", "config", "bot_events", "cwl",
    "clan", "player", "misc", "profile", "war",
    "background_management", "help", "start_commands", "stop_commands",
    "error_handler", "last_online", "war_events"
]

if secrets.live is False:
    initial_extensions.append("experiment")
    initial_extensions.append("cwl-war_events")
else:
    if datetime.datetime.now(IST).strftime("%d") in ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13']:
        initial_extensions.append('cwl-war_events')
    elif datetime.datetime.now(IST).strftime("%d") in ['23', '24', '25', '26', '27']:
        initial_extensions.append('games')

if secrets.live is False:
    default_prefix = "++"
    bot_token = secrets.bot_token_test
    database = secrets.postgres_uri_test

    coc_client = coc.login(secrets.coc_email_test, secrets.coc_password_test, client=coc.Client, key_names="ClashFreakTestCC",
                           key_count=5, throttle_limit=40, throttler=coc.BatchThrottler, cache_max_size=1000)

    coc_last_online = coc.login("roypriyam7991@gmail.com", 'priyamroy@29', client=coc.EventsClient, key_names="CLashFreakLastOnlineTest",
                                key_count=3, throttle_limit=20, throttler=coc.BatchThrottler, cache_max_size=1000)

    coc_client_events = coc.login(secrets.coc_email_test, secrets.coc_password_test, client=coc.EventsClient,
                                  key_names="CLashFreakTestCC", key_count=2, throttle_limit=20, throttler=coc.BatchThrottler,
                                  cache_max_size=1000)

    coc_client_imp = coc.login(secrets.coc_email_test, secrets.coc_password_test, client=coc.EventsClient,
                               key_names="CLashFreakTestCC", key_count=3, throttle_limit=30, throttler=coc.BatchThrottler,
                               cache_max_size=1000)
    coc_war = coc.login("priyamroy291201@gmail.com", secrets.coc_password_live, client=coc.EventsClient,
                        key_names="CLashFreakTest", key_count=3, throttle_limit=30, throttler=coc.BatchThrottler, cache_max_size=None)

else:
    default_prefix = None
    bot_token = secrets.bot_token_live
    database = secrets.postgres_uri_live

    coc_client = coc.login(secrets.coc_email_live, secrets.coc_password_live, client=coc.Client, key_names="ClashFreak",
                           key_count=5, throttle_limit=40, throttler=coc.BatchThrottler, cache_max_size=100)

    coc_client_events = coc.login(secrets.coc_email_live, secrets.coc_password_live, client=coc.EventsClient, key_names="CLashFreak",
                                  key_count=2, throttle_limit=20, throttler=coc.BatchThrottler, cache_max_size=None)

    coc_last_online = coc.login("roypriyam7991@gmail.com", 'priyamroy@29', client=coc.EventsClient, key_names="CLashFreakLastOnline",
                                key_count=3, throttle_limit=20, throttler=coc.BatchThrottler, cache_max_size=None)

    coc_client_imp = coc.login(secrets.coc_email_live, secrets.coc_password_live, client=coc.EventsClient,
                               key_names="CLashFreak", key_count=3, throttle_limit=30, throttler=coc.BatchThrottler, cache_max_size=None)

    coc_war = coc.login("priyamroy291201@gmail.com", secrets.coc_password_live, client=coc.EventsClient,
                        key_names="CLashFreak", key_count=3, throttle_limit=30, throttler=coc.BatchThrottler, cache_max_size=100)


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
        self.version = "v1.5"
        self.client_id = secrets.client_id
        self.owner_ids = {554882868091027456, 753235286066200596}

        self.prefixes = dict()
        self.disable = list()
        self.blacklisted = list()
        self.blacklisted_guild = list()
        # self.handler = AntiSpamHandler(self, warn_threshold=5, message_duplicate_count=0,
        #                                ignore_bots=False, no_punish=True, message_duplicate_accuracy=1)
        # self.tracker = AntiSpamTracker(self.handler, 10)

        self.coc = coc_client
        self.coc_events = coc_client_events
        self.coc_events_imp = coc_client_imp
        self.coc_last_online = coc_last_online
        self.coc_war = coc_war

        self.clan_games_tags = list()
        self.last_online_tags = list()
        self.clan_member_logs_tags = list()
        self.war_tags = list()

        self.scheduler = AsyncIOScheduler()
        self.start_time = datetime.datetime.utcnow()
        self.session = aiohttp.ClientSession(loop=self.loop)

    async def on_ready(self):
        self.scheduler.start()
        await self.war_tags_fetch()
        print(f'Successfully logged in!\nSharded to {len(self.guilds)} guilds')

    async def on_message(self, message):
        if message.author.id in self.blacklisted:
            return

        # data = await self.handler.propagate(message)
        # self.tracker.update_cache(message, data)
        # if self.tracker.is_spamming(message):
        #     await message.channel.send('Test')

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
        elif re.match(f"^<@!?{self.user.id}>", message.content) and len(message.content) == len(f"<@!{self.user.id}>"):
            try:
                embed = discord.Embed(description=f"Hello {message.author.mention}!\n"
                                                  f"My Prefix for this server is **`{self.prefixes.get(message.guild.id, '+')}`**. "
                                                  f"Run **`{self.prefixes.get(message.guild.id, '+')}help`** to see my commands.\n"
                                                  f"**[Support Server](https://discord.gg/VmK3hQmysq)**", colour=0x1faaea)
                await message.channel.send(embed=embed)
            except discord.errors.Forbidden:
                pass

        if check >= 30:
            await self.process_commands(message)
        elif message.content.startswith(f"{self.prefixes.get(message.guild.id, '+')}"):
            try:
                embed = discord.Embed(description=f"Hello {message.author.mention} Seems that you are new to Discord!\n"
                                                  f"Please wait for at least 30 minutes before using my commands. Thank you!", colour=0x1faaea)
                await message.channel.send(embed=embed)
            except discord.errors.Forbidden:
                pass

    async def war_tags_fetch(self):
        query_war_update_tags = await self.db.fetch(
            """SELECT clan_tag FROM clan_war_feed WHERE update IS True and channel_id IS NOT NULL""")
        self.war_tags = [n[0] for n in query_war_update_tags]

    @classmethod
    async def setup(cls):
        bot = cls()
        try:
            bot.db = await DataBase.create_pool(bot=bot, url=database, loop=bot.loop)
            query = "SELECT channel_id FROM disabled_channels"
            fetch = await bot.db.fetch(query)
            bot.disable = [n[0] for n in fetch]

            query = "SELECT guild_id, guild_prefix FROM guilds_prefix WHERE guild_prefix is not null "
            fetch = await bot.db.fetch(query)
            bot.prefixes = {n["guild_id"]: n["guild_prefix"] for n in fetch}

            query = 'SELECT user_id from blacklisted_users'
            fetch = await bot.db.fetch(query)
            bot.blacklisted = [n[0] for n in fetch]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
            bot.last_online_tags = [n[0] for n in query]

            query = await bot.db.fetch(
                """SELECT clan_tag FROM clan_member_log WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
            bot.clan_member_logs_tags = [n[0] for n in query]

            query_clan_games = await bot.db.fetch(
                """SELECT clan_tag FROM clan_cg_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
            bot.clan_games_tags = [n[0] for n in query_clan_games]

            for extension in initial_extensions:
                try:
                    bot.load_extension(f"cogs.{extension}")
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