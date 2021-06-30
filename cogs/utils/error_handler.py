import datetime
import io
import logging
import textwrap
import traceback

import coc
import discord
from discord.ext import commands

import config
from cogs.utils import custom_error
from cogs.utils import paginator

log = logging.getLogger()


def readable_time(delta_seconds):
    if delta_seconds < 0:
        ago = True
        delta_seconds = - delta_seconds
    else:
        ago = False

    hours, remainder = divmod(int(delta_seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    days, hours = divmod(hours, 24)

    if days == 1:
        fmt = '{d}d {h}h {m}m'
    elif hours:
        fmt = '{h}h {m}m'
    elif minutes:
        fmt = '{m}m {s}s'
    else:
        fmt = '{s}s'

    fmt = fmt.format(d=days, h=hours, m=minutes, s=seconds)
    if ago:
        return f'{fmt} ago'
    return fmt


# noinspection PyProtectedMember
async def error_handler(ctx, error):
    error = getattr(error, 'original', error)
    if hasattr(ctx.command, 'on_error'):
        return

    if ctx.cog:
        if ctx.cog._get_overridden_method(ctx.cog.cog_command_error) is not None:
            return

    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, paginator.CannotPaginate):
        log.info('command raised checks failure: %s, author: %s', ctx.invoked_with, ctx.author.id)
        return await ctx.send(str(error))

    if isinstance(error, (commands.MissingPermissions, RuntimeError, discord.Forbidden)):
        log.info('command raised no bot permissions: %s, author: %s, error: %s', ctx.invoked_with, ctx.author.id, error)
        return await ctx.send(
            str(error) if error else f"Please cross check the bot permission in channel and try again. "
                                     f"Run {ctx.prefix}permissions to check permissions")

    if isinstance(error, (commands.BadArgument, commands.BadUnionArgument)):
        ctx.command.reset_cooldown(ctx)
        if str(error):
            return await ctx.send(embed=ctx.error_helper.error_embed(str(error)))
        else:
            return

    if isinstance(error, commands.BotMissingPermissions):
        ctx.command.reset_cooldown(ctx)
        return await ctx.send(str(error))

    if isinstance(error, commands.ExpectedClosingQuoteError):
        return await ctx.send(str(error))

    if isinstance(error, commands.CommandOnCooldown):
        if await ctx.bot.is_owner(ctx.author):
            return await ctx.reinvoke()
        if error:
            time = readable_time(error.retry_after)
            log.info('command raised cool down error: %s', ctx.invoked_with)
            return await ctx.send(f'You\'re on cool down. Try running command again in - {time}')

    if isinstance(error, coc.PrivateWarLog):
        return await ctx.send('It appears that clan has a private war log. To obtain the regular war data the war '
                              'log should be public.')

    if isinstance(error, coc.Maintenance):
        return await ctx.send('Seems that COC API is under maintenance? Please try after it ends!')

    if isinstance(error, coc.GatewayError):
        return await ctx.send('Something went wrong with the API request. Please try again after sometime. '
                              'If this persists then report at support server.')

    if isinstance(error, coc.HTTPException):
        log.info('coc api raised %s for command %s', error, ctx.invoked_with)
        if error:
            return await ctx.send(f'COC API returned {error.message}. If this continues then please join the support '
                                  'server!')
    ctx.command.reset_cooldown(ctx)

    if isinstance(error, discord.errors.HTTPException):
        return await ctx.send("Oh! looks like something is wrong. Please report it on Support Server - "
                              "https://discord.gg/VmK3hQmysq")
    if isinstance(error, (discord.Forbidden, discord.NotFound)):
        return

    if error:
        e = discord.Embed(title='Command Error', colour=0xff3333)
        e.add_field(name='Name', value=ctx.command.qualified_name)
        e.add_field(name='Author', value=f'{ctx.author} (ID: {ctx.author.id})')

        fmt = f'Channel: {ctx.channel} (ID: {ctx.channel.id})'
        if ctx.guild:
            fmt = f'{fmt}\nGuild: {ctx.guild} (ID: {ctx.guild.id})'

        e.add_field(name='Location', value=fmt, inline=False)
        e.add_field(name='Content', value=textwrap.shorten(ctx.message.content, width=512))

        exc = ''.join(traceback.format_exception(type(error), error, error.__traceback__, chain=False))

        log.exception('unhandled error occurred, command: %s, author: %s', ctx.invoked_with, ctx.author.id,
                      exc_info=error)

        if len(exc) > 2000:
            fp = io.BytesIO(exc.encode('utf-8'))
            e.description = "Traceback was too long."
            return await ctx.send(embed=e, file=discord.File(fp, 'traceback.txt'))

        e.description = f'```py\n{exc}\n```'

        e.timestamp = datetime.datetime.utcnow()
        if not config.live:
            return await ctx.send(embed=e)
        await ctx.bot.error_webhook.send(embed=e)
        if isinstance(error, commands.CheckFailure):
            return
        if config.live:
            try:
                await ctx.send("Oh! looks like something is wrong. I have reported it to the bot "
                               "owner. Feel free to join Support Server - https://discord.gg/VmK3hQmysq")
            except discord.Forbidden:
                pass


# noinspection PyBroadException,PyUnusedLocal
async def discord_event_error(bot, event_method, *args, **kwargs):
    e = discord.Embed(title='Discord Event Error', colour=0xff3333)
    e.add_field(name='Event', value=event_method)
    e.description = f'```py\n{traceback.format_exc()}\n```'
    e.timestamp = datetime.datetime.utcnow()

    args_str = ['```py']
    for index, arg in enumerate(args):
        args_str.append(f'[{index}]: {arg!r}')
    args_str.append('```')
    e.add_field(name='Args', value='\n'.join(args_str), inline=False)
    try:
        await bot.error_webhook.send(embed=e)
    except:
        pass


async def custom_error_handler(ctx, exception):
    error = getattr(exception, 'original', exception)

    if isinstance(error, custom_error.ZeroPositionError):
        embed = ctx.error_helper.error_embed(
            description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
        return await ctx.send(embed=embed)
    elif isinstance(error, custom_error.NegativeError):
        embed = ctx.error_helper.error_embed(
            description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
        return await ctx.send(embed=embed)
    elif isinstance(error, custom_error.NotFoundError):
        if ctx.cog.qualified_name == 'Player':
            value = 'Player'
        else:
            value = 'Clan'
        embed = ctx.error_helper.error_embed(
            description=f"{value} for the provided tag doesn't exist. Please check your tag!")
        return await ctx.send(embed=embed)
    elif isinstance(error, commands.CommandOnCooldown):
        if await ctx.bot.is_owner(ctx.author):
            return await ctx.reinvoke()
        time = readable_time(error.retry_after)
        return await ctx.send(f"**You are on cool down. Retry after: {time}**")
    elif isinstance(error, coc.Maintenance):
        embed = ctx.error_helper.error_embed(
            description="Clash of Clans API is currently under Maintenance. Please wait until then :)")
        return await ctx.send(embed=embed)
    elif isinstance(error, commands.BotMissingPermissions):
        return await ctx.send(str(error))
    elif isinstance(error, custom_error.InvalidArgumentError):
        embed = ctx.error_helper.error_embed(description="Looks like an invalid argument!")
        return await ctx.send(embed=embed)
    elif isinstance(error, custom_error.DetailsNotFoundError):
        embed = ctx.error_helper.error_embed(description="Can't find any Tag linked for the user in my database..")
        return await ctx.send(embed=embed)
    elif isinstance(error, custom_error.WrongTagError):
        embed = ctx.error_helper.error_embed(
            description="You didn't give me a proper tag, Please check your tag!")
        return await ctx.send(embed=embed)
    elif isinstance(error, commands.CheckFailure):
        return await ctx.send(str(error))
    else:
        await ctx.send("Oh! looks like something is wrong. I have reported it to the bot "
                       "owner. Feel free to join Support Server - https://discord.gg/VmK3hQmysq")

        e = discord.Embed(title='Command Error', colour=0xff3333)
        e.add_field(name='Name', value=ctx.command.qualified_name)
        e.add_field(name='Author', value=f'{ctx.author} (ID: {ctx.author.id})')

        fmt = f'Channel: {ctx.channel} (ID: {ctx.channel.id})'
        if ctx.guild:
            fmt = f'{fmt}\nGuild: {ctx.guild} (ID: {ctx.guild.id})'

        e.add_field(name='Location', value=fmt, inline=False)
        e.add_field(name='Content', value=textwrap.shorten(ctx.message.content, width=512))

        exc = ''.join(
            traceback.format_exception(type(error), error, error.__traceback__, chain=False))
        e.description = f'```py\n{exc}\n```'

        e.timestamp = datetime.datetime.utcnow()
        if not config.live:
            return await ctx.send(embed=e)
        await ctx.bot.error_webhook.send(embed=e)
