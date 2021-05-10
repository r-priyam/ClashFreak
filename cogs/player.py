import asyncio

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils import custom_error
from cogs.utils import player_helper
from cogs.utils.error_handler import custom_error_handler


# noinspection PyBroadException
class Player(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, custom_error.DatabaseError):
            embed = ctx.error_helper.error_embed(
                                  description=f"No Player is Linked to your profile. To link one please do `{ctx.prefix}"
                                              f"add player #PlayerTag`.\n To look for an individual player run "
                                              f"`{ctx.prefix}{ctx.command.qualified_name} #PlayerTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, custom_error.WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No account is linked at the position you have provided to your profile. Run `{ctx.prefix}"
                            f"userinfo` to check the position of linked accounts. To link a new account use `{ctx.prefix}"
                            f"add player #PlayerTag`")
            await ctx.send(embed=embed)
        else:
            await custom_error_handler(ctx, error)

    @staticmethod
    async def user_player(ctx, player_tag=None, position=None):
        query = """SELECT tag FROM players WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if player_tag is position is None:
            if not fetch:
                raise custom_error.DatabaseError()
            player_tag = [n[0] for n in fetch][0]
            player = await ctx.coc.get_player(player_tag)
            return player
        elif player_tag is not position is None:
            if player_tag.isdigit() and len(str(player_tag)) < 2:
                if int(player_tag) == 0:
                    raise custom_error.ZeroPositionError()
                if not fetch:
                    raise custom_error.DatabaseError()
                try:
                    player_tag = [n[0] for n in fetch][int(player_tag) - 1]
                except IndexError:
                    raise custom_error.WrongPositionError()
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag.isdigit() and len(str(player_tag)) > 13:
                query = """SELECT tag FROM players WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(player_tag))
                if not fetch:
                    raise custom_error.DetailsNotFoundError()
                player_tag = [n[0] for n in fetch][0]
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag.startswith('<@') and player_tag.endswith('>'):
                query = """SELECT tag FROM players WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(player_tag[2:-1]))
                except ValueError:
                    raise custom_error.InvalidArgumentError()
                if not fetch:
                    raise custom_error.DetailsNotFoundError()
                player_tag = [n[0] for n in fetch][0]
                player = await ctx.coc.get_player(player_tag)
                return player
            elif player_tag[0] == '-':
                raise custom_error.NegativeError()
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    raise custom_error.WrongTagError()
                try:
                    player = await ctx.coc.get_player(player_tag)
                except coc.NotFound:
                    raise custom_error.NotFoundError()
                return player
        else:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(player_tag[2:-1]) if player_tag.startswith('<@') else int(player_tag))
            except ValueError:
                raise custom_error.InvalidArgumentError()
            if not fetch:
                raise custom_error.DetailsNotFoundError()
            try:
                player_tag = [n[0] for n in fetch][int(position) - 1]
            except IndexError:
                raise custom_error.DetailsNotFoundError()
            player = await ctx.coc.get_player(player_tag)
            return player

    async def say_player(self, ctx, player):
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>",
                              colour=ctx.green
                              )
        msg = await ctx.send(embed=embed)
        data = await player_helper.command_player(player)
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
                    a = await player_helper.player_troops(player)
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
                        clan = await self.bot.coc.get_clan(player.clan.tag)
                        embed = discord.Embed(
                            description="Fetching Data <a:loading:784651381419409408>",
                            colour=ctx.green
                        )
                        await msg.edit(embed=embed)
                        a = await player_helper.player_clan_detail(clan)
                        await msg.edit(embed=a)
                        await msg.remove_reaction(reaction, user)
                elif str(reaction) == "<:10:768856818361171968>":
                    break
            except asyncio.TimeoutError:
                try:
                    await msg.clear_reactions()
                except:
                    pass
                finally:
                    break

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
        data = await player_helper.player_troops(player)
        await message.edit(embed=data)

    @commands.command(aliases=['u'])
    async def upgrades(self, ctx, player_tag=None, pos=None):
        player = await self.user_player(ctx, player_tag, pos)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops_checker(player)
        await message.edit(embed=data)


def setup(bot):
    bot.add_cog(Player(bot))
