import asyncio

import discord
from discord.ext import commands

from cogs.utils import checks, converters, player_helper


# noinspection PyBroadException
class Player(commands.Cog):
    #  All the classes in this cog, their commands are mentioned over here as
    #  i am not intrested in overridding the default help very much.
    """All the commands related to a player

    **`{prefix}player`**
    Tells you about the player, player clan and player troops

    **`{prefix}troops`**
    Tells you about the player all laboratory items and heroes

    **`{prefix}upgrades`**
    Tells you about the upgradable laboratory items and heroes
    """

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
    async def player(self, ctx, *args):
        """Tells you about the player, player clan and player troops.
        React on bot reactions to get the player clan and troops information respectively.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}player`
        <:02:813801187992141824>`{prefix}player #2RUYVJVU`
        <:03:813801187882172466>`{prefix}player Nick_`
        <:04:813801188809375764>`{prefix}player @Nick_#8044`
        <:05:813801189417156638>`{prefix}player 2`

        **Wondering what's `Database Position`? Run `{prefix}help database` for the help.**
        """

        player = await converters.UserPlayerConverter().convert(ctx, *args)
        await self.say_player(ctx, player)

    @commands.command(aliases=['t', 'units'])
    async def troops(self, ctx, *args):
        """Tells you about the player all laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}troops`
        <:02:813801187992141824>`{prefix}troops #2RUYVJVU`
        <:03:813801187882172466>`{prefix}troops Nick_`
        <:04:813801188809375764>`{prefix}troops @Nick_#8044`
        <:05:813801189417156638>`{prefix}troops 2`

        **Wondering what's `Database Position`? Run `{prefix}help database` for the help.**
        """

        player = await converters.UserPlayerConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops(player)
        await message.edit(embed=data)

    @commands.command(aliases=['u'])
    async def upgrades(self, ctx, *args):
        """Tells you about the upgradable laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}upgrades`
        <:02:813801187992141824>`{prefix}upgrades #2RUYVJVU`
        <:03:813801187882172466>`{prefix}upgrades Nick_`
        <:04:813801188809375764>`{prefix}upgrades @Nick_#8044`
        <:05:813801189417156638>`{prefix}upgrades 2`

        **Wondering what's `Database Position`? Run `{prefix}help database` for the help.**
        """

        player = await converters.UserPlayerConverter().convert(ctx, *args)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops_checker(player)
        await message.edit(embed=data)


def setup(bot):
    bot.add_cog(Player(bot))
