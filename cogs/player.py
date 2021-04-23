import asyncio

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.custom_error import DatabaseError, WrongPosition, WrongTag, ZeroPosition, Negative, NotFound, \
    DetailsNotFound, InvalidArgument
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.player_helper import command_player
from cogs.utils.player_helper import player_troops, player_clan_detail, player_troops_checker


class Player(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
            return False
        return True

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, DatabaseError):
            embed = discord.Embed(title="Error",
                                  description=f"No Player is Linked to your profile. To link one please do "
                                              f"`{ctx.prefix}add player #PlayerTag`.\n To look for an individual player run "
                                              f"`{ctx.prefix}{ctx.command.qualified_name} #PlayerTag`",
                                  colour=ctx.red)
            return await ctx.send(embed=embed)

        elif isinstance(error, ZeroPosition):
            e = discord.Embed(
                description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
            return await ctx.send(embed=e)

        elif isinstance(error, WrongPosition):
            e = discord.Embed(
                description=f"No account is linked at the position you have provided to your profile. Run `{ctx.prefix}userinfo` to check the "
                            f"position of linked accounts. To link a new account use `{ctx.prefix}add player #PlayerTag`")
            return await ctx.send(embed=e)

        elif isinstance(error, Negative):
            e = discord.Embed(
                description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
            return await ctx.send(embed=e)

        elif isinstance(error, WrongTag):
            embed = discord.Embed(title="Error",
                                  description="You didn't give me a proper tag, Please check your tag!",
                                  colour=ctx.red)
            return await ctx.send(embed=embed)

        elif isinstance(error, NotFound):
            embed = discord.Embed(title="Error",
                                  description="Player for the provided tag doesn't exist. Please check your tag!",
                                  colour=ctx.red)
            return await ctx.send(embed=embed)

        elif isinstance(error, DetailsNotFound):
            return await ctx.send("Can't find any Player account linked for the user in my database..")

        elif isinstance(error, InvalidArgument):
            return await ctx.send("Looks like an invalid argument!")

        elif isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        else:
            await custom_error_handler(ctx, error)

    @staticmethod
    async def user_player(ctx, player_tag=None, position=None):
        query = """SELECT tag FROM players WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if player_tag is position is None:
            if not fetch:
                raise DatabaseError()
            else:
                player_tag = [n[0] for n in fetch][0]
            player = await ctx.coc.get_player(player_tag)
            return player
        elif player_tag is not position is None:
            if player_tag.isdigit() and len(str(player_tag)) < 2:
                if int(player_tag) == 0:
                    raise ZeroPosition()
                if not fetch:
                    raise DatabaseError()
                try:
                    player_tag = [n[0] for n in fetch][int(player_tag) - 1]
                except IndexError:
                    raise WrongPosition()
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag.isdigit() and len(str(player_tag)) > 13:
                query = """SELECT tag FROM players WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(player_tag))
                if not fetch:
                    raise DetailsNotFound()
                player_tag = [n[0] for n in fetch][0]
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag.startswith('<@') and player_tag.endswith('>'):
                query = """SELECT tag FROM players WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(player_tag[2:-1]))
                except ValueError:
                    raise InvalidArgument()
                if not fetch:
                    raise DetailsNotFound()
                player_tag = [n[0] for n in fetch][0]
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag[0] == '-':
                raise Negative()
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    raise WrongTag()
                try:
                    player = await ctx.coc.get_player(player_tag)
                except coc.NotFound:
                    raise NotFound()
                return player
        else:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(player_tag[2:-1]) if player_tag.startswith('<@') else int(player_tag))
            except ValueError:
                raise InvalidArgument()
            if not fetch:
                raise DetailsNotFound()
            else:
                try:
                    player_tag = [n[0] for n in fetch][int(position) - 1]
                except IndexError:
                    raise DetailsNotFound()
            player = await ctx.coc.get_player(player_tag)
            return player

    async def say_player(self, ctx, player):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>",
                              colour=ctx.green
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
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        await msg.remove_reaction(reaction, user)
                    else:
                        clan = await self.bot.coc.get_player(player.clan.tag)
                        embed = discord.Embed(
                            description="Fetching Data <a:loading:784651381419409408>",
                            colour=ctx.green
                        )
                        await msg.edit(embed=embed)
                        a = await player_clan_detail(clan)
                        await msg.edit(embed=a)
                        await msg.remove_reaction(reaction, user)
                elif str(reaction) == "<:10:768856818361171968>":
                    break
            except asyncio.TimeoutError:
                return await msg.clear_reactions()

    @staticmethod
    async def account_error(ctx):
        embed = discord.Embed(title="Error",
                              description=f"No Player Account is Linked to your profile. To link one please do "
                                          f"`{ctx.prefix}add base #BaseTag`.\n To look for an individual player run "
                                          f"`{ctx.prefix}{ctx.command.qualified_name} #BaseTag`",
                              colour=ctx.red)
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
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def not_found_error(ctx):
        embed = discord.Embed(title="Error",
                              description="Player for the provided tag doesn't exist. Please check your tag!",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @commands.command(aliases=['p'])
    @checks.start_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def player(self, ctx, player_tag=None, pos=None):
        player = await self.user_player(ctx, player_tag, pos)
        await self.say_player(ctx, player)

    @commands.command(aliases=['t', 'units'])
    async def troops(self, ctx, player_tag=None, pos=None):
        player = await self.user_player(ctx, player_tag, pos)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_troops(player)
        await message.edit(embed=data)

    @commands.command(aliases=['u'])
    async def upgrades(self, ctx, player_tag=None, pos=None):
        player = await self.user_player(ctx, player_tag, pos)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_troops_checker(player)
        await message.edit(embed=data)


def setup(bot):
    bot.add_cog(Player(bot))
