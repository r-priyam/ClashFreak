import coc
import discord
from discord.ext import commands
import logging
from discord.ext.commands.errors import *

log = logging.getLogger(__name__)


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


class ErrorHandler(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if hasattr(ctx.command, 'on_error'):
            return
        if isinstance(error, CheckFailure):
            log.info('command raised checks failure: %s, author: %s', ctx.invoked_with, ctx.author.id)
            return await ctx.send(str(error))
        if isinstance(error, (BadUnionArgument, PrivateMessageOnly,
                              NoPrivateMessage, ConversionError)):
            return await ctx.send(embed=discord.Embed(description=f'{str(error)}', colour=0xff3333))

        if isinstance(error, CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            time = readable_time(error.retry_after)
            return await ctx.send(embed=discord.Embed(description=f"You are on cooldown to use this command. Try again in {time}"))

        elif isinstance(error, BotMissingPermissions):
            return await ctx.send('I am missing these permissions to do this command:'
                                  f'\n{self.lts(error.missing_perms)}')

        elif isinstance(error, MissingRequiredArgument):
            if ctx.command.qualified_name in ["badge"]:
                return await ctx.send(embed=discord.Embed(description=f'Please provide the Clan Tag', colour=0xff3333))

        elif isinstance(error, CheckFailure):
            if ctx.command.qualified_name in ['eval', 'reload', 'unload', 'load']:
                message = ctx.message
                if ctx.guild is None:
                    destination = 'Private Message'
                else:
                    destination = f'#{message.channel} ({message.guild})'
                await self.bot.get_channel(799608233924362250).send(embed=discord.Embed(
                    description=f'{message.created_at}: {message.author} in {destination}: {message.content}', colour=0xff3333))

        elif isinstance(error, MissingPermissions):
            return await ctx.send('You are missing these permissions to do this command:'
                                  f'\n{self.lts(error.missing_perms)}')

        elif isinstance(error, (BotMissingAnyRole, BotMissingRole)):
            e = discord.Embed(description=f'I am missing these roles to do this command:'
                                          f'\n{self.lts(error.missing_roles or [error.missing_role])}')
            return await ctx.send(embed=e)

        elif isinstance(error, coc.errors.Maintenance):
            return await ctx.send("API is currently in maintenance, please check it after sometime")

        elif isinstance(error, (discord.Forbidden, discord.NotFound)):
            return
        elif isinstance(error, CommandNotFound):
            return
        elif isinstance(error, discord.errors.HTTPException):
            return await ctx.send(embed=discord.Embed(description="Oh! looks like something is wrong. Feel free to report it on Support Server - https://discord.gg/wCa7raUdHU",
                                                      colour=0xff3333))
        elif isinstance(error, discord.errors.Forbidden):
            pass
        elif isinstance(error, discord.ext.commands.errors.ExpectedClosingQuoteError):
            if ctx.command.qualified_name in ['prefix']:
                return await ctx.send('Expected closing ".\nTry to choose a good prefix please except quotes.')
        else:
            raise error

    @staticmethod
    def lts(list_: list):
        return ', '.join([obj.name if isinstance(obj, discord.Role) else str(obj).replace('_', ' ') for obj in list_])


def setup(bot):
    bot.add_cog(ErrorHandler(bot))