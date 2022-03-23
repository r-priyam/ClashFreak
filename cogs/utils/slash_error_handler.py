from __future__ import annotations

import contextlib
import traceback
from typing import Optional, Union

import coc
import discord
from discord import app_commands
from discord.ext import commands

import config


async def send_message(
    interaction: discord.Interaction, message: Optional[str] = None, embed: Optional[discord.Embed] = None
) -> None:
    if interaction.response.is_done():
        with contextlib.suppress(discord.HTTPException, discord.NotFound):
            if embed:
                await interaction.edit_original_message(content=message, embed=embed)
                return

            await interaction.edit_original_message(content=message, embed=embed)
            return

    with contextlib.suppress(discord.HTTPException):
        if embed:
            return await interaction.response.send_message(content=message, embed=embed, ephemeral=True)

        return await interaction.response.send_message(content=message, ephemeral=True)


async def error_handler(
    bot,
    interaction: discord.Interaction,
    command: Union[app_commands.AppCommand, app_commands.ContextMenu],
    exception: app_commands.AppCommandError,
) -> None:
    if not isinstance(exception, app_commands.CommandInvokeError):
        return

    exc = exception.original

    # coc.py errors
    if isinstance(exc, coc.PrivateWarLog):
        return await send_message(interaction, 'Access denied, clan war log is private.')

    if isinstance(exc, coc.InvalidArgument):
        return await send_message(interaction, 'Invalid tag. Please check your input.')

    if isinstance(exc, coc.Maintenance):
        return await send_message(interaction, 'COC API is under maintenance. Please try again later after it ends.')

    if isinstance(exc, coc.GatewayError):
        return await send_message(interaction, 'API Gateway error. Please try again later.')

    if isinstance(exc, coc.HTTPException):
        return await send_message(
            interaction, f'COC API returned {exc.message}. If this continues, please report at support server.'
        )

    # discord.py errors
    if isinstance(exc, commands.BadArgument):
        return await send_message(interaction, str(exc))

    e = discord.Embed(title="Command Error", colour=0xFF3333)
    e.add_field(name="Name", value=command.name)
    e.add_field(name="Author", value=f"{interaction.user.name} (ID: {interaction.user.id})")

    fmt = f"Channel: {interaction.channel} (ID: {interaction.channel_id})"
    if interaction.guild:
        fmt = f"{fmt}\nGuild: {interaction.guild} (ID: {interaction.guild_id})"

    e.add_field(name="Location", value=fmt, inline=False)
    if interaction.data:
        e.add_field(name='Args', value=interaction.data.get('options', ''))
    exc = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__, chain=False))
    e.description = f"```py\n{exc}\n```"
    e.timestamp = discord.utils.utcnow()

    if not config.live:
        return await send_message(interaction, embed=e)

    assert bot.error_webhook
    await bot.error_webhook.send(embed=e)
    await send_message(
        interaction,
        "Oh! looks like something is wrong. I have reported it to the bot owner. Feel free to join Support Server "
        "- https://discord.gg/VmK3hQmysq",
    )
