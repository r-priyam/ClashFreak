import datetime
import logging
import traceback
from pathlib import Path

import aiohttp
import discord
import orjson
import pytz  # type: ignore
import sentry_sdk
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord.ext import commands

import config
from cogs.utils import context
from cogs.utils.error_handler import discord_event_error, error_handler
from cogs.utils.slash import Cooldown, SlashCommand, SlashContext

log = logging.getLogger()
sentry_sdk.init(config.sentry_key, traces_sample_rate=1.0, ignore_errors=[KeyboardInterrupt])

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
]


def _prefix_callable(bot, msg):
    user_id = bot.user.id
    prefix = [f"<@!{user_id}> ", f"<@{user_id}>"]
    if config.prefix is None:
        prefix.extend([bot.prefixes.get(msg.guild.id, "+")])
    else:
        prefix.extend([bot.prefixes.get(msg.guild.id, "++")])
    return prefix


class ClashFreak(commands.Bot):
    def __init__(self, **kwargs):
        allowed_mentions = discord.AllowedMentions(roles=True, everyone=False, users=True)
        intents = discord.Intents(
            guilds=True,
            guild_messages=True,
            guild_reactions=True,
            members=True,
            emojis=True,
        )
        super().__init__(
            command_prefix=_prefix_callable,
            case_insensitive=True,
            cached_messages=False,
            chunk_guilds_at_startup=False,
            heartbeat_timeout=150.0,
            strip_after_prefix=True,
            allowed_mentions=allowed_mentions,
            intents=intents,
            enable_debug_events=True,
        )
        self.version = "v3.0"
        self.client_id = config.client_id
        self.owner_ids = (554882868091027456, 753235286066200596)

        self.db = kwargs.pop("db")
        self.prefixes = kwargs.pop("prefixes")
        self.disable = kwargs.pop("disable")
        self.blacklisted = kwargs.pop("blacklisted")
        self.blacklisted_guilds = kwargs.pop("blacklisted_guilds")
        self.maintenance = False
        self.clan_games = False
        self.persistent_views_added = False
        self.slash_commands_ready = False

        self.coc = kwargs.pop("coc")
        self.coc_war = kwargs.pop("coc_war")
        self.coc_donation = kwargs.pop("coc_donation")
        self.coc_events_imp = kwargs.pop("coc_events_imp")
        self.coc_last_online = kwargs.pop("coc_last_online")
        self.coc_events = kwargs.pop("coc_events")

        self.clan_games_tags = kwargs.pop("clan_games_tags")
        self.last_online_tags = kwargs.pop("last_online_tags")
        self.clan_donation_tags = kwargs.pop("clan_donation_tags")
        self.donation_board_tags = kwargs.pop("donation_board_tags")
        self.clan_member_logs_tags = kwargs.pop("clan_member_logs_tags")

        self.scheduler = AsyncIOScheduler()
        self.scheduler.start()
        self.time_zone = pytz.timezone("Asia/Kolkata")
        self.start_time = datetime.datetime.utcnow()
        self.session = aiohttp.ClientSession(loop=self.loop)
        self.error_webhook = discord.Webhook.partial(
            id=config.error_hook_id,
            token=config.error_hook_token,
            session=self.session,
        )

        self.setup_cooldown = commands.CooldownMapping.from_cooldown(3, 20.0, commands.BucketType.guild)
        self.activity_cooldown = commands.CooldownMapping.from_cooldown(2, 12.0, commands.BucketType.user)
        self.cwl_cooldown = commands.CooldownMapping.from_cooldown(4, 40.0, commands.BucketType.user)
        self.tournament_cooldown = commands.CooldownMapping.from_cooldown(4, 120.0, commands.BucketType.user)
        self.global_cooldown = commands.CooldownMapping.from_cooldown(3, 12.0, commands.BucketType.user)

        for extension in initial_extensions:
            try:
                self.load_extension(extension)
            except Exception:
                traceback.print_exc()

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
                try:
                    await ctx.send(
                        f"My Prefix for this server is `{self.prefixes.get(message.guild.id, '+')}`. "
                        f"Run **`{self.prefixes.get(message.guild.id, '+')}help`** to see my commands."
                    )
                except discord.HTTPException:
                    return
            return

        try:
            await self.invoke(ctx)
        finally:
            await ctx.release()

    #  slash commands stuff
    async def bulk_upsert_slash_commands(self, payload):
        if self.application_id:
            return await self.http.bulk_upsert_global_commands(self.application_id, payload)

    async def process_slash_commands(self, interaction, command):
        ctx = SlashContext(self, interaction, command)
        if await Cooldown(self, ctx, command).apply_cooldown(ctx) is False:
            return

        if ctx.author.id in self.blacklisted:
            return

        cmd = SlashCommand(self, command)
        await cmd.__call__(ctx)

    async def on_interaction(self, interaction):
        if interaction.type != discord.InteractionType.application_command:
            return

        if str(interaction.channel.type) == "private":
            await interaction.response.send_message(content="Bot commands can't be used in DMs!", ephemeral=True)
            return

        await interaction.response.defer()
        print(interaction.data.get("name"), interaction.data)
        # command = self.get_command(interaction.data.get("name"))
        # if command:
        #     await self.process_slash_commands(interaction, command)

    async def on_connect(self):
        if self.slash_commands_ready:
            return

        command_files = [p.stem for p in Path(".").glob("data/slash_commands/*.json")]
        total_commands = []
        for file in command_files:
            with open(f"data/slash_commands/{file}.json", "r") as command_file:
                total_commands.extend(orjson.loads(command_file.read())["commands"])

        payload = orjson.loads(orjson.dumps(total_commands, option=orjson.OPT_INDENT_2).decode("utf-8"))
        await self.bulk_upsert_slash_commands(payload)
        print(f"Successfully synced {len(payload)} global slash commands.")

    async def on_ready(self):
        print(f"Started successfully. Current latency is {self.latency * 1000}ms")

    async def on_command_error(self, ctx, exception):
        try:
            return await error_handler(ctx, exception)
        except Exception as exc:
            log.exception("exception when logging command error", exc_info=exc)

    async def on_error(self, event_method, *args, **kwargs):
        return await discord_event_error(self, event_method, *args, **kwargs)

    async def run(self, *args):
        try:
            await self.start(*args, reconnect=True)
        except KeyboardInterrupt:
            await self.close()

    async def close(self):
        await self.session.close()
        await super().close()
