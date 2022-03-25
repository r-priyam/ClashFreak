from __future__ import annotations

import contextlib
import datetime
import logging
import traceback
from typing import List, Union

import aiohttp
import asyncpg
import coc
import discord
import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord import app_commands
from discord.ext import commands

import config
from cogs.utils import context
from cogs.utils.error_handler import discord_event_error, error_handler
from cogs.utils.slash_error_handler import error_handler as slash_error_handler

log = logging.getLogger()

initial_extensions = [
    "cogs.activity",
    "cogs.admin",
    "cogs.background_management",
    "cogs.boards_syncer",
    "cogs.bot_events",
    "cogs.clan",
    "cogs.config_",
    "cogs.cwl",
    # 'cogs.cwl_war_events',
    "cogs.data_syncer",
    "cogs.games",
    "cogs.last_online",
    "cogs.misc",
    "cogs.player",
    "cogs.profile",
    "cogs.start_commands",
    "cogs.stats",
    "cogs.stop_commands",
    "cogs.war",
    "cogs.war_events",
    "cogs.tournament",
    "cogs.support",
    'cogs.slash_commands.clan',
    'cogs.slash_commands.player',
    'cogs.slash_commands.profile',
    'cogs.slash_commands.start',
    'cogs.slash_commands.stop',
]


class ClashFreak(commands.AutoShardedBot):
    def __init__(
        self,
        db: asyncpg.pool.Pool,
        disable: List[int],
        blacklisted: List[int],
        blacklisted_guilds: List[int],
        clash_client: coc.client.Client,
        coc_war: coc.client.Client,
        coc_donation: coc.client.Client,
        coc_events_imp: coc.client.Client,
        coc_last_online: coc.client.Client,
        coc_events: coc.client.Client,
        clan_games_tags: List[str],
        last_online_tags: List[str],
        clan_donation_tags: List[str],
        donation_board_tags: List[str],
        clan_member_logs_tags: List[str],
    ):
        super().__init__(
            command_prefix=(f"<@!{config.client_id}> ", f"<@{config.client_id}>"),
            case_insensitive=True,
            cached_messages=False,
            chunk_guilds_at_startup=False,
            heartbeat_timeout=150.0,
            strip_after_prefix=True,
            allowed_mentions=discord.AllowedMentions(roles=True, everyone=False, users=True),
            intents=discord.Intents(guilds=True, guild_messages=True, members=True),
            enable_debug_events=True,
        )
        self.version = "v3.5"
        self.client_id = config.client_id
        self.owner_ids = (554882868091027456, 753235286066200596)

        self.db = db
        self.disable = disable
        self.blacklisted = blacklisted
        self.blacklisted_guilds = blacklisted_guilds
        self.maintenance: bool = False
        self.clan_games: bool = False
        self.persistent_views_added = False

        self.coc = clash_client
        self.coc_war = coc_war
        self.coc_donation = coc_donation
        self.coc_events_imp = coc_events_imp
        self.coc_last_online = coc_last_online
        self.coc_events = coc_events

        self.clan_games_tags = clan_games_tags
        self.last_online_tags = last_online_tags
        self.clan_donation_tags = clan_donation_tags
        self.donation_board_tags = donation_board_tags
        self.clan_member_logs_tags = clan_member_logs_tags

        self.scheduler = AsyncIOScheduler()
        self.scheduler.start()
        self.time_zone = pytz.timezone("Asia/Kolkata")
        self.start_time = datetime.datetime.now(datetime.timezone.utc)
        self.session = None
        self.error_webhook = None
        self.ready = False
        self.tree.on_error = self.on_app_command_error  # type: ignore

    @staticmethod
    async def get_or_fetch_member(guild, member_id):
        member = guild.get_member(member_id)
        if member is not None:
            return member
        members = await guild.query_members(limit=1, user_ids=[member_id], cache=True)
        if not members:
            return None
        return members[0]

    # Normal commands stuff
    async def on_message(self, message):
        if message.author.bot:
            return
        await self.process_commands(message)

    async def process_commands(self, message):
        ctx = await self.get_context(message, cls=context.Context)

        if ctx.author.id in self.blacklisted:
            return

        if message.channel.id in self.disable and ctx.command:
            try:
                if ctx.command.qualified_name == "enable":
                    await ctx.command.invoke(ctx)
                return
            except AttributeError:
                return

        if ctx.command is None:
            if message.reference is None and self.user in message.mentions:
                with contextlib.suppress(discord.HTTPException):
                    await ctx.send(
                        "My Prefix for this server is `@Clash Freak`. Run **`@Clash Freak help`** to see my commands."
                    )
            return

        try:
            await self.invoke(ctx)
        finally:
            await ctx.release()

    async def on_ready(self):
        if not self.ready:
            self.ready = True
            await self.tree.sync()
            print(f"Started successfully. Current latency is {self.latency * 1000}ms")

    async def setup_hook(self) -> None:
        self.session = aiohttp.ClientSession(loop=self.loop)
        self.error_webhook = discord.Webhook.partial(
            id=config.error_hook_id,
            token=config.error_hook_token,
            session=self.session,
        )
        for extension in initial_extensions:
            try:
                await self.load_extension(extension)
            except Exception:
                traceback.print_exc()

    async def on_command_error(self, ctx, exception):
        try:
            return await error_handler(ctx, exception)
        except Exception as exc:
            log.exception("exception when logging command error", exc_info=exc)

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        command: Union[app_commands.AppCommand, app_commands.ContextMenu],
        exception: app_commands.AppCommandError,
    ) -> None:
        await slash_error_handler(self, interaction, command, exception)

    async def on_error(self, event_method, *args, **kwargs):
        return await discord_event_error(self, event_method, *args, **kwargs)

    async def run(self, *args):
        try:
            await self.start(*args, reconnect=True)
        except KeyboardInterrupt:
            assert self.session
            await self.session.close()
            await self.close()

    async def close(self):
        await super().close()
