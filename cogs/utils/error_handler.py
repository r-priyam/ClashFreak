import datetime
import logging
import textwrap
import traceback

import coc
import discord
import humanize
from discord.ext import commands

import config
from cogs.utils import paginator
from discord.slash import errors

log = logging.getLogger()


async def error_handler(ctx, error):
    error = getattr(error, "original", error)
    if hasattr(ctx.command, "on_error"):
        return

    if ctx.cog and ctx.cog._get_overridden_method(ctx.cog.cog_command_error) is not None:
        return

    if isinstance(error, errors.CommandNotFound):
        return await ctx.send(
            "I can't find any return value for this command. Due to discord limitations it takes a while for "
            "commands to sync. Please wait before running again, You can visit support server for further help."
        )

    if isinstance(error, (discord.NotFound, commands.CommandNotFound, commands.CheckFailure)):
        return

    if isinstance(error, commands.CommandOnCooldown):
        if await ctx.bot.is_owner(ctx.author):
            return await ctx.reinvoke()
        if error:
            time = humanize.naturaldelta(datetime.timedelta(seconds=error.retry_after))
            log.warn(
                "command raised cool down error: %s author: %s id: %s", ctx.invoked_with, ctx.author, ctx.author.id
            )
            return await ctx.send(f"You're on cool down. Try running command again in: {time}")

    if isinstance(error, (commands.MissingPermissions, RuntimeError, discord.Forbidden)):
        return await ctx.send(
            str(error)
            if error
            else f"Please cross check the bot permission in channel and try "
            f"again. Run {ctx.prefix}permissions to check permissions"
        )

    ctx.command.reset_cooldown(ctx)
    # reset the cooldown for all the error after this because i have some bad error handling..

    if isinstance(error, paginator.CannotPaginate):
        return await ctx.send(str(error))

    if isinstance(error, (commands.BadArgument, commands.BadUnionArgument)) and str(error):
        return await ctx.send(embed=ctx.error_helper.error_embed(str(error)))

    if isinstance(error, commands.MissingRequiredArgument):
        return await ctx.send(
            f"Doesn't looks like a correct argument. "
            f"Please see how to use the command with `+help {ctx.command.qualified_name}`"
        )

    if isinstance(error, commands.BotMissingPermissions):
        return await ctx.send(str(error))

    if isinstance(error, commands.ExpectedClosingQuoteError):
        return await ctx.send(str(error))

    if isinstance(error, coc.PrivateWarLog):
        return await ctx.send(
            "It appears that clan has a private war log. To obtain the regular war data the war "
            "log should be public."
        )

    if isinstance(error, coc.InvalidArgument):
        return await ctx.send("Seems like an invalid tag. Please check your tag!")

    if isinstance(error, coc.Maintenance):
        return await ctx.send("Seems that COC API is under maintenance? Please try after it ends!")

    if isinstance(error, coc.GatewayError):
        return await ctx.send(
            "Something went wrong with the API request. Please try again after sometime. "
            "If this persists then report at support server."
        )

    if isinstance(error, coc.HTTPException) and error:
        return await ctx.send(
            f"COC API returned {error.message}. If this continues then please join the support " "server!"
        )

    if error:
        print(ctx.command.qualified_name, ctx.args)
        e = discord.Embed(title="Command Error", colour=ctx.red)
        e.add_field(name="Name", value=ctx.command.qualified_name)
        e.add_field(name="Author", value=f"{ctx.author} (ID: {ctx.author.id})")

        fmt = f"Channel: {ctx.channel} (ID: {ctx.channel.id})"
        if ctx.guild:
            fmt = f"{fmt}\nGuild: {ctx.guild} (ID: {ctx.guild.id})"

        e.add_field(name="Location", value=fmt, inline=False)
        try:
            e.add_field(name="Content", value=textwrap.shorten(ctx.message.content, width=512))
        except AttributeError:
            message = f"{ctx.command.qualified_name}{ctx.args}"
            e.add_field(name="Content", value=textwrap.shorten(message, width=512))
        exc = "".join(traceback.format_exception(type(error), error, error.__traceback__, chain=False))
        e.description = f"```py\n{exc}\n```"
        e.timestamp = discord.utils.utcnow()
        if not config.live:
            return await ctx.send(embed=e)
        await ctx.bot.error_webhook.send(embed=e)
        try:
            await ctx.send(
                "Oh! looks like something is wrong. I have reported it to the bot "
                "owner. Feel free to join Support Server - https://discord.gg/VmK3hQmysq"
            )
        except discord.Forbidden:
            pass


# noinspection PyBroadException,PyUnusedLocal
async def discord_event_error(bot, event_method, *args, **kwargs):
    e = discord.Embed(title="Discord Event Error", colour=0xFF3333)
    e.add_field(name="Event", value=event_method)
    e.description = f"```py\n{traceback.format_exc()}\n```"
    e.timestamp = discord.utils.utcnow()

    args_str = ["```py"]
    for index, arg in enumerate(args):
        args_str.append(f"[{index}]: {arg!r}")
    args_str.append("```")
    e.add_field(name="Args", value="\n".join(args_str), inline=False)
    try:
        await bot.error_webhook.send(embed=e)
    except:
        pass
