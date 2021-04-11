import asyncio
import logging
import textwrap
import traceback
from datetime import datetime

import coc
import secrets
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.player_helper import command_player
from cogs.utils.player_helper import player_troops, player_clan_detail, player_troops_checker

error_colour = 0xff3333
fetch_data = 0x33ccff
log = logging.getLogger(__name__)


class Player(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
            return False
        return True

    async def say_player(self, ctx, player):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>",
                              colour=fetch_data
                              )
        msg = await ctx.send(embed=embed)
        data = await command_player(player)
        await msg.edit(embed=data)
        reactions = ["<:barracks:773511808173473843>", "<:clan_castle:761846013623009290>"]
        for reaction in reactions:
            await msg.add_reaction(reaction)
        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add",
                                                         check=lambda r, u: r.message.id == msg.id and str(r) in
                                                         reactions and u == ctx.author, timeout=80.0)

                if str(reaction) == reactions[0]:
                    a = await player_troops(player)
                    await msg.edit(embed=a)
                    await msg.remove_reaction(reaction, user)
                elif str(reaction) == reactions[1]:
                    if not player.clan:
                        embed = discord.Embed(title="**Oops**",
                                              description="Player isn't in a Clan!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        await msg.remove_reaction(reaction, user)
                    else:
                        clan = await self.bot.coc.get_clan(player.clan.tag)
                        embed = discord.Embed(
                            description="Fetching Data <a:loading:784651381419409408>",
                            colour=fetch_data
                        )
                        await msg.edit(embed=embed)
                        a = await player_clan_detail(clan)
                        await msg.edit(embed=a)
                        await msg.remove_reaction(reaction, user)
                elif str(reaction) == "<:10:768856818361171968>":
                    break
            except asyncio.TimeoutError:
                await msg.clear_reactions()

    @staticmethod
    async def account_error(ctx):
        embed = discord.Embed(title="Error",
                              description=f"No Player Account is Linked to your profile. To link one please do "
                                          f"`{ctx.prefix}add base #BaseTag`.\n To look for an individual player run "
                                          f"`{ctx.prefix}{ctx.command.qualified_name} #BaseTag`",
                              colour=error_colour)
        await ctx.send(embed=embed)

    @staticmethod
    async def zero_position_error(ctx):
        e = discord.Embed(
            description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def position_error(ctx, pos):
        e = discord.Embed(
            description=f"No account is linked at {pos} position in your Profile. Run `{ctx.prefix}userinfo` to check the "
                        f"position of linked accounts. To link a new account use `{ctx.prefix}add base #BaseTag`")
        await ctx.send(embed=e)

    @staticmethod
    async def negative_error(ctx):
        e = discord.Embed(
            description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def proper_tag_error(ctx):
        embed = discord.Embed(title="Error",
                              description="You didn't give me a proper tag, Please check your tag!",
                              colour=error_colour)
        await ctx.send(embed=embed)

    @staticmethod
    async def not_found_error(ctx):
        embed = discord.Embed(title="Error",
                              description="Player for the provided tag doesn't exist. Please check your tag!",
                              colour=error_colour)
        await ctx.send(embed=embed)

    @commands.command(aliases=['p'])
    @checks.start_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def player(self, ctx, player_tag=None, pos=None):
        query = "SELECT tag FROM players WHERE user_id = $1"
        if player_tag is pos is None:
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.account_error(ctx)
            else:
                player_tag = [n[0] for n in fetch][0]
            player = await self.bot.coc.get_player(player_tag)
            await self.say_player(ctx, player)
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                fetch = await ctx.db.fetch(query, ctx.author.id)
                if not fetch:
                    return await self.account_error(ctx)
                try:
                    player_tag = [n[0] for n in fetch][pos - 1]
                except IndexError:
                    return await self.position_error(ctx, pos)
                await self.say_player(ctx, player_tag)
            elif player_tag[0] == '-':
                return await self.negative_error(ctx)
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    return await self.proper_tag_error(ctx)
                try:
                    player = await ctx.coc.get_player(player_tag)
                except coc.NotFound:
                    return await self.not_found_error(ctx)
                await self.say_player(ctx, player)

    @commands.command(aliases=['t', 'units'])
    async def troops(self, ctx, player_tag=None, pos=None):
        query = "SELECT tag FROM players WHERE user_id = $1"
        if player_tag is pos is None:
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.account_error(ctx)
            else:
                player_tag = [n[0] for n in fetch][0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            player = await ctx.coc.get_player(player_tag)
            a = await player_troops(player)
            await msg.edit(embed=a)
            return
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                fetch = await ctx.db.fetch(query, ctx.author.id)
                if not fetch:
                    return await self.account_error(ctx)
                try:
                    player = [n[0] for n in fetch][pos - 1]
                except IndexError:
                    return await self.position_error(ctx, pos)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                player = await ctx.coc.get_player(player)
                a = await player_troops(player)
                await msg.edit(embed=a)
                return
            elif player_tag[0] == '-':
                return await self.negative_error(ctx)
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    return await self.proper_tag_error(ctx)
                try:
                    player = await ctx.coc.get_player(player_tag)
                except coc.NotFound:
                    return await self.not_found_error(ctx)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                a = await player_troops(player)
                await msg.edit(embed=a)

    @commands.command(aliases=['u'])
    async def upgrades(self, ctx, player_tag=None, pos=None):
        query = "SELECT tag FROM players WHERE user_id=$1"
        if player_tag is pos is None:
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.account_error(ctx)
            else:
                player_tag = [n[0] for n in fetch][0]
            player = await ctx.coc.get_player(player_tag)
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            a = await player_troops_checker(player)
            await msg.edit(embed=a)
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                fetch = await ctx.db.fetch(query, ctx.author.id)
                if not fetch:
                    return await self.account_error(ctx)
                try:
                    player_tag = [n[0] for n in fetch][pos - 1]
                except IndexError:
                    return await self.position_error(ctx, pos)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                player = await self.bot.coc.get_player(player_tag)
                a = await player_troops_checker(player)
                await msg.edit(embed=a)
            elif player_tag[0] == '-':
                return await self.negative_error(ctx)
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    return await self.proper_tag_error(ctx)
                try:
                    player = await ctx.coc.get_player(player_tag)
                except coc.NotFound:
                    return await self.not_found_error(ctx)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                a = await player_troops_checker(player)
                await msg.edit(embed=a)

    @player.error
    @troops.error
    @upgrades.error
    async def player_error_handler(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        else:
            await ctx.send(
                embed=discord.Embed(description="Oh! looks like something is wrong. I have reported it to the bot "
                                                "owner. Feel free to join Support Server - https://discord.gg/wCa7raUdHU",
                                    colour=0xff3333))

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

            e.timestamp = datetime.utcnow()
            if not secrets.live:
                return await ctx.send(embed=e)
            await ctx.bot.error_webhook.send(embed=e)


def setup(bot):
    bot.add_cog(Player(bot))
