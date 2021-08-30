from __future__ import annotations

import datetime

import discord
import humanize
from discord.ext import commands

from cogs.utils.error_handler import error_handler
from cogs.utils.helper_classes import EmbedHelper


class Cooldown:
    def __init__(self, bot, ctx, command) -> None:
        self.bot = bot
        self.ctx = ctx
        self.command = command

    async def apply_cooldown(self, ctx) -> bool:
        bucket = self.bot.global_cooldown.get_bucket(self.ctx.message)
        current = self.ctx.message.created_at.timestamp()
        retry_after = bucket.update_rate_limit(current)
        if retry_after:
            time = humanize.naturaldelta(datetime.timedelta(seconds=retry_after))
            await self.ctx.edit(
                embed=ctx.error_helper.error_embed(f"You're on cool down. Try running command again in: {time}")
            )
            return False
        return True


class SlashCommand(commands.Command):
    def __init__(self, bot, command):
        self.bot = bot
        self.command = command

    async def __call__(self, ctx: SlashContext):
        try:
            if await self.command.can_run(ctx):
                try:
                    await self.command.callback(self.bot, ctx, None)
                except Exception as e:
                    await error_handler(ctx, e)
                else:
                    self.bot.dispatch("slash_command_completion", ctx)
        except commands.CommandError as exc:
            await ctx.edit(embed=ctx.error_helper.error_embed(str(exc)))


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


class SlashContext:
    """Helper context class for slash commands, Feel free to explore my noobness!"""

    __slots__ = (
        "admin",
        "author",
        "bot",
        "command",
        "cog",
        "channel",
        "interaction",
        "guild",
        "manage_guild",
        "prefix",
        "message",
    )

    def __init__(self, bot, interaction, command: commands.Command) -> None:
        self.prefix = "/"
        self.bot = bot
        self.command = command
        self.cog = command.cog
        self.interaction = interaction
        self._from_data(interaction)

    def _from_data(self, data) -> None:
        self.author = data.user
        self.guild = data.guild
        self.channel = data.channel
        self.message = SlashMessage(self.bot, self.interaction)
        self.admin: bool = data.permissions.administrator
        self.manage_guild: bool = data.permissions.manage_guild

    @property
    def args(self):
        #  it's gonna need a good rework
        arguments = self.interaction.data.get("options", None)
        if not arguments:
            return None
        return [n["value"] for n in arguments]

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

    async def send(self, **kwargs):
        if not self.interaction.response.is_done:
            await self.interaction.response.send_message(**kwargs)
            return
        await self.interaction.followup.send(**kwargs)

    async def edit(self, **kwargs):
        await self.interaction.edit_original_message(**kwargs)
