import datetime
import logging

import aiohttp
import discord
import pytz
import sentry_sdk
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord.ext import commands

import config
from cogs.utils import context
from cogs.utils.error_handler import discord_event_error, error_handler

log = logging.getLogger()
sentry_sdk.init(config.sentry_key, traces_sample_rate=1.0, ignore_errors=[KeyboardInterrupt])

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
            intents=intents
        )

        self.version = 'v3.0'
        self.client_id = config.client_id
        self.owner_ids = (554882868091027456, 753235286066200596)

        self.disable = []
        self.ready = False
        self.prefixes = {}
        self.blacklisted = []
        self.maintenance = False
        self.blacklisted_guilds = []

        self.clan_games_tags = []
        self.last_online_tags = []
        self.clan_donation_tags = []
        self.donation_board_tags = []
        self.clan_member_logs_tags = []

        self.scheduler = AsyncIOScheduler()
        self.time_zone = pytz.timezone('Asia/Kolkata')
        self.start_time = datetime.datetime.utcnow()
        self.session = aiohttp.ClientSession(loop=self.loop)
        self.error_webhook = discord.Webhook.partial(id=config.error_hook_id, token=config.error_hook_token,
                                                     adapter=discord.AsyncWebhookAdapter(session=self.session))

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
                    await ctx.send(f"My Prefix for this server is `{self.prefixes.get(message.guild.id, '+')}`. "
                                   f"Run **`{self.prefixes.get(message.guild.id, '+')}help`** to see my commands.")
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

    async def on_ready(self):
        if self.ready:
            return

        self.ready = True
        self.scheduler.start()
        print(f'Started successfully. Current latency is {self.latency * 1000}ms')

    async def close(self):
        await self.session.close()
        await super().close()

    async def load_cache(self):
        self.disable = [n[0] for n in await self.db.fetch('SELECT channel_id FROM disabled_channels')]
        self.blacklisted = [n[0] for n in await self.db.fetch('SELECT user_id from blacklisted_users')]
        self.blacklisted_guilds = [n[0] for n in await self.db.fetch('SELECT guild_id from blacklisted_guilds')]

        prefix_fetch = await self.db.fetch('SELECT guild_id, guild_prefix FROM guilds_config')
        self.prefixes = {n['guild_id']: n['guild_prefix'] for n in prefix_fetch}

        don_board_fetch = await self.db.fetch('SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL')
        self.donation_board_tags = [n[0] for n in don_board_fetch]

        last_online_fetch = await self.db.fetch('SELECT clan_tag FROM clan_last_online_board')
        self.last_online_tags = [n[0] for n in last_online_fetch]

        clan_member_log_fetch = await self.db.fetch('SELECT clan_tag FROM clan_member_log WHERE channel_id IS NOT NULL')
        self.clan_member_logs_tags = [n[0] for n in clan_member_log_fetch]

        clan_games_fetch = await self.db.fetch('SELECT clan_tag FROM clan_cg_board WHERE channel_id IS NOT NULL')
        self.clan_games_tags = [n[0] for n in clan_games_fetch]

        don_logs_fetch = await self.db.fetch('SELECT clan_tag FROM clan_donation_logs WHERE toggle IS TRUE')
        self.clan_donation_tags = [n[0] for n in don_logs_fetch]

    def load_cogs(self):
        for extension in initial_extensions:
            try:
                self.load_extension(extension)
            except (commands.ExtensionError, ImportError):
                log.exception(f'Failed to load extension {extension}')

    @classmethod
    async def run(cls, **kwargs):
        self = cls()
        details = kwargs.get
        self.db = details('database')
        self.coc = details('coc_client')
        self.coc_war = details('coc_war')
        self.coc_donation = details('coc_donations')
        self.coc_events = details('coc_client_events')
        self.coc_events_imp = details('coc_client_imp')
        self.coc_last_online = details('coc_last_online')
        await self.load_cache()
        self.load_cogs()

        try:
            await self.start(config.bot_token, reconnect=True)
        except KeyboardInterrupt:
            await self.close()
