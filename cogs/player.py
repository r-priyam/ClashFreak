import asyncio

import discord
from discord.ext import commands

from cogs.utils import checks, converters, player_helper


# noinspection PyBroadException
class Player(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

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
    async def player(self, ctx, player_tag=None):
        player = await converters.PlayerConverter().convert(ctx, player_tag)
        await self.say_player(ctx, player)

    @commands.command(aliases=['t', 'units'])
    async def troops(self, ctx, player_tag=None):
        player = await converters.PlayerConverter().convert(ctx, player_tag)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops(player)
        await message.edit(embed=data)

    @commands.command(aliases=['u'])
    async def upgrades(self, ctx, player_tag=None):
        player = await converters.PlayerConverter().convert(ctx, player_tag)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops_checker(player)
        await message.edit(embed=data)


def setup(bot):
    bot.add_cog(Player(bot))
