from __future__ import annotations

import datetime

import discord
import humanize
from discord.ext import commands

from cogs.utils.error_handler import error_handler
from cogs.utils.helper_classes import EmbedHelper
from cogs.utils.slash_converters import UserArgumentParser


class Cooldown:
    def __init__(self, bot, ctx, command) -> None:
        self.bot = bot
        self.ctx = ctx
        self.command = command

    @property
    def get_type(self):
        if self.command.cog_name in ("Start", "Stop"):
            return self.bot.setup_cooldown
        if self.command.cog_name == "Activity":
            return self.bot.activity_cooldown
        if self.command.cog_name == "Cwl":
            return self.bot.cwl_cooldown
        if self.command.cog_name == "Tournament":
            return self.bot.tournmanet_cooldown
        return self.bot.global_cooldown

    async def apply_cooldown(self, ctx) -> bool:
        cooldown_object = self.get_type
        bucket = cooldown_object.get_bucket(self.ctx.message)
        current = self.ctx.message.created_at.timestamp()
        retry_after = bucket.update_rate_limit(current)
        print(retry_after, current, bucket, cooldown_object)
        if retry_after:
            time = humanize.naturaldelta(datetime.timedelta(seconds=retry_after))
            text = f"You're on cool down. Try running command again in: {time}"
            await self.ctx.send(embed=ctx.error_helper.error_embed(text))
            return False
        return True


class SlashCommand(commands.Command):
    def __init__(self, bot):
        self.bot = bot

    async def __call__(self, ctx: SlashContext):
        try:
            if await ctx.command.can_run(ctx):
                try:
                    if ctx.command.clean_params:
                        await ctx.command.callback(self.bot, ctx, ctx.args or None)
                    else:
                        await ctx.command.callback(self.bot, ctx)
                except Exception as exc:
                    await error_handler(ctx, exc)
                else:
                    self.bot.dispatch("slash_command_completion", ctx)
        except commands.CommandError as exc:
            await ctx.send(embed=ctx.error_helper.error_embed(str(exc)))


class SlashMessage(discord.Message):
    def __init__(self, bot: commands.Bot, interaction: discord.Interaction):
        self._state = bot._get_state()
        self.id = int(interaction.id)
        self.author = interaction.user  # type: ignore
        self.webhook_id = None
        self.guild = interaction.guild
        self.reactions = []
        self.attachments = []
        self.embeds = []
        self.application = None
        self.activity = None
        self.channel = interaction.channel  # type: ignore
        self.flags = discord.MessageFlags._from_value(0)
        self._edited_timestamp = None
        self.type = discord.MessageType.default
        self.mention_everyone = False
        self.tts = False
        self.content = None  # type: ignore
        self.nonce = None
        self.stickers = []
        self.components = []

    @property
    def created_at(self):
        return discord.utils.snowflake_time(self.id)


class SlashContext(UserArgumentParser):
    """Helper context class for slash commands, Feel free to explore my noobness!"""

    __slots__ = (
        "admin",
        "author",
        "bot",
        "command",
        "command_type",
        "cog",
        "channel",
        "interaction",
        "guild",
        "manage_guild",
        "prefix",
        "message",
    )

    def __init__(self, bot, interaction) -> None:
        super().__init__(bot=bot, interaction=interaction)
        self.prefix = "/"
        self.bot = bot
        self.command = bot.get_command(self.command_name)
        self.cog = self.command.cog
        self.interaction = interaction
        self.command_type = "slash"
        self._from_data(interaction)

    def _from_data(self, data) -> None:
        self.author = data.user
        self.guild = data.guild
        self.channel = data.channel
        self.message = SlashMessage(self.bot, self.interaction)
        self.admin: bool = data.permissions.administrator
        self.manage_guild: bool = data.permissions.manage_guild

    @property
    def db(self):
        return self.bot.db

    @property
    def coc(self):
        return self.bot.coc

    @property
    def error_helper(self):
        return EmbedHelper(self.bot)

    @property
    def green(self):
        return 0x4C9A48

    @property
    def red(self):
        return 0xFF3333

    @property
    def args(self):
        print(self._args)
        return self._args

    async def send(self, **kwargs):
        await self.interaction.edit_original_message(**kwargs)

    async def send_multiples(self, **kwargs):
        await self.interaction.followup.send(**kwargs)
