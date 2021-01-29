import coc
import discord
import asyncio
import logging
from discord.ext import commands
from coc import utils
from cogs.utils.player_helper import player_troops, player_clan_detail, player_troops_checker
from cogs.utils.player_helper import command_player

error_colour = 0xb61717
fetch_data = 0x33ccff
log = logging.getLogger(__name__)


class Player(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="player")
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def player(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}player are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player info/i #BASETAG       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player troop/t #BASETAG      `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player clan/c #BASETAG       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player upgrade/u #BASETAG    `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player info/i #ABC           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player troop/t #ABC          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player clan/c #ABC           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}player upgrade/u #ABC        `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help player** for more help.\n"
                                          f"**If you have linked any account to __Bot__ then you can \nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}player command 1 or 2`**\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help db** for further help.",
                              color=0x00afff)
            await ctx.send(embed=e)

    @player.command(aliases=['i'])
    async def info(self, ctx, player_tag=None, pos=None):
        if player_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                  f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player info/i #basetag",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                player_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            player = await self.bot.coc.get_player(player_tag)
            data = await command_player(player)
            await asyncio.sleep(0.5)
            await msg.edit(embed=data)
            await msg.add_reaction(f"<:barracks:773511808173473843>")
            await msg.add_reaction(f"<:clan_castle:761846013623009290>")
            while True:
                try:
                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and
                                                                                                str(r) in
                                                                ["<:barracks:773511808173473843>", "<:clan_castle:761846013623009290>"] and u == ctx.author, timeout=60.0)

                    if str(reaction) == "<:barracks:773511808173473843>":
                        player = await self.bot.coc.get_player(player_tag)
                        a = await player_troops(player)
                        await msg.edit(embed=a)
                        await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "<:clan_castle:761846013623009290>":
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
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                      f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player info/i #basetag",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    player = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Base is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked bases"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                player = await self.bot.coc.get_player(player)
                data = await command_player(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=data)
                await msg.add_reaction(f"<:barracks:773511808173473843>")
                await msg.add_reaction(f"<:clan_castle:761846013623009290>")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add",
                                                                 check=lambda r, u: r.message.id == msg.id and
                                                                                    str(r) in
                                                                                    ["<:barracks:773511808173473843>",
                                                                                     "<:clan_castle:761846013623009290>"] and u == ctx.author,
                                                                 timeout=60.0)

                        if str(reaction) == "<:barracks:773511808173473843>":
                            player = await self.bot.coc.get_player(player.tag)
                            a = await player_troops(player)
                            await msg.edit(embed=a)
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:clan_castle:761846013623009290>":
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
            elif player_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                await ctx.send(embed=e)
                return
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    player = await self.bot.coc.get_player(player_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Player for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                data = await command_player(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=data)
                await msg.add_reaction(f"<:barracks:773511808173473843>")
                await msg.add_reaction(f"<:clan_castle:761846013623009290>")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add",
                                                                 check=lambda r, u: r.message.id == msg.id and
                                                                                    str(r) in
                                                                                    ["<:barracks:773511808173473843>",
                                                                                     "<:clan_castle:761846013623009290>"] and u == ctx.author,
                                                                 timeout=60.0)

                        if str(reaction) == "<:barracks:773511808173473843>":
                            player = await self.bot.coc.get_player(player_tag)
                            a = await player_troops(player)
                            await msg.edit(embed=a)
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:clan_castle:761846013623009290>":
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

    @player.command(aliases=['t', 'units'])
    async def troop(self, ctx, player_tag=None, pos=None):
        if player_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                  f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player troops/t #basetag",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                player_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            player = await self.bot.coc.get_player(player_tag)
            a = await player_troops(player)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a)
            return
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                      f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player troops/t #basetag",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    player = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Base is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked bases"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                player = await self.bot.coc.get_player(player)
                a = await player_troops(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)
                return
            elif player_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                await ctx.send(embed=e)
                return
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    player = await self.bot.coc.get_player(player_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Player for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                a = await player_troops(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)

    @player.command(aliases=['c'])
    async def clan(self, ctx, player_tag=None, pos=None):
        if player_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                  f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player clan/c #basetag",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                player_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            player = await self.bot.coc.get_player(player_tag)
            if not player.clan:
                embed = discord.Embed(title="**Oops**",
                                      description="Player isn't in a Clan!",
                                      colour=error_colour)
                await msg.edit(embed=embed)
                return
            else:
                clan = await self.bot.coc.get_clan(player.clan.tag)
                a = await player_clan_detail(clan)
                await msg.edit(embed=a)
                return
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                    await msg.edit(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
                if not query:
                    e = discord.Embed(title="Error",
                                          description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                      f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player clan/c #basetag",
                                          colour=error_colour)
                    await msg.edit(embed=e)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    player = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Base is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked bases"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag`")
                    await msg.edit(embed=e)
                    return
                player = await self.bot.coc.get_player(player)
                if not player.clan:
                    embed = discord.Embed(title="**Oops**",
                                          description="Player isn't in a Clan!",
                                          colour=error_colour)
                    await msg.edit(embed=embed)
                    return
                else:
                    clan = await self.bot.coc.get_clan(player.clan.tag)
                    a = await player_clan_detail(clan)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=a)
                    return
            elif player_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                await ctx.send(embed=e)
                return
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    player = await self.bot.coc.get_player(player_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Player for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                if not player.clan:
                    embed = discord.Embed(title="**Oops**",
                                          description="Player isn't in a Clan!",
                                          colour=error_colour)
                    await msg.edit(embed=embed)
                    return
                else:
                    clan = await self.bot.coc.get_clan(player.clan.tag)
                    a = await player_clan_detail(clan)
                    await asyncio.sleep(0.5)
                    await msg.edit(embed=a)

    @player.command(aliases=['u'])
    async def upgrade(self, ctx, player_tag=None, pos=None):
        if player_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                  f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player troops/t #basetag",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                player_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            player = await self.bot.coc.get_player(player_tag)
            a = await player_troops_checker(player)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a)
        elif player_tag is not pos is None:
            if player_tag.isdigit():
                pos = int(player_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Base is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag` "
                                                      f"To look for an individual player please run {self.bot.prefixes.get(ctx.guild.id, '+')}player troops/t #basetag",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    player = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Base is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked bases"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #basetag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                player = await self.bot.coc.get_player(player)
                a = await player_troops_checker(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)
            elif player_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for more help.")
                await ctx.send(embed=e)
                return
            else:
                player_tag = coc.utils.correct_tag(player_tag)
                if not utils.is_valid_tag(player_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    player = await self.bot.coc.get_player(player_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Player for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                a = await player_troops_checker(player)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)


def setup(bot):
    bot.add_cog(Player(bot))