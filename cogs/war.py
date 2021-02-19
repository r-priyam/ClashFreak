import discord
import coc
from discord.ext import commands
from coc import utils
import asyncio
from cogs.utils.war_helper import war_attack, clan_war

error_colour = 0xff3333
fetch_data = 0x33ccff


class War(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def war(self, ctx, clan_tag=None, pos=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if clan_tag is pos is None:
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`"
                                                      f". To look for an individual clan please run ``{self.bot.prefixes.get(ctx.guild.id, '+')}war #clantag``",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                else:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[0]
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except (coc.PrivateWarLog, coc.NotFound) as error:
                    if error.__class__.__name__ == 'PrivateWarLog':
                        embed = discord.Embed(title="Error",
                                              description="Private War Log!!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        return
                    else:
                        embed = discord.Embed(title="Error",
                                              description="Clan for provided tag doesn't exist. Please check your tag!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        return
                data = await clan_war(war)
                await asyncio.sleep(0.3)
                try:
                    await msg.edit(embed=data)
                    return
                except discord.errors.HTTPException:
                    await msg.edit(embed=discord.Embed(description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                return
            elif clan_tag is not pos is None:
                if clan_tag.isdigit():
                    pos = int(clan_tag)
                    if pos == 0:
                        e = discord.Embed(
                            description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                        await ctx.send(embed=e)
                        return
                    query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                    if not query:
                        embed = discord.Embed(title="Error",
                                              description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`.` "
                                                          f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}war #clantag`",
                                              colour=error_colour)
                        await ctx.send(embed=embed)
                        return
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=fetch_data
                    )
                    msg = await ctx.send(embed=embed)
                    try:
                        db_tag = [n[0] for n in query]
                        clan = db_tag[pos-1]
                    except IndexError:
                        e = discord.Embed(
                            description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                        f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                        await msg.edit(embed=e)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                    data = await clan_war(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=data)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return
                elif clan_tag[0] == '-':
                    e = discord.Embed(
                        description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                else:
                    clan_tag = coc.utils.correct_tag(clan_tag)
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=fetch_data
                    )
                    msg = await ctx.send(embed=embed)
                    if not utils.is_valid_tag(clan_tag):
                        embed = discord.Embed(title="Error",
                                              description="You didn't give me a proper tag! Please check your tag!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan_tag)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                    data = await clan_war(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=data)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return

    @commands.command()
    async def attacks(self, ctx, clan_tag=None, pos=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if clan_tag is pos is None:
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`."
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}attacks #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                else:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[0]
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except (coc.PrivateWarLog, coc.NotFound) as error:
                    if error.__class__.__name__ == 'PrivateWarLog':
                        embed = discord.Embed(title="Error",
                                              description="Private War Log!!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        return
                    else:
                        embed = discord.Embed(title="Error",
                                              description="Clan for provided tag doesn't exist. Please check your tag!",
                                              colour=error_colour)
                        await msg.edit(embed=embed)
                        return
                message = await war_attack(war)
                await asyncio.sleep(0.3)
                try:
                    await msg.edit(embed=message)
                    return
                except discord.errors.HTTPException:
                    await msg.edit(embed=discord.Embed(description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                return
            elif clan_tag is not pos is None:
                if clan_tag.isdigit():
                    pos = int(clan_tag)
                    if pos == 0:
                        e = discord.Embed(
                            description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                        await ctx.send(embed=e)
                        return
                    query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                    if not query:
                        embed = discord.Embed(title="Error",
                                              description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`.` "
                                                          f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}attacks #clantag`",
                                              colour=error_colour)
                        await ctx.send(embed=embed)
                        return
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=fetch_data
                    )
                    msg = await ctx.send(embed=embed)
                    try:
                        db_tag = [n[0] for n in query]
                        clan = db_tag[pos-1]
                    except IndexError:
                        e = discord.Embed(
                            description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                        f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                        await msg.edit(embed=e)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                    message = await war_attack(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=message)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return
                elif clan_tag[0] == '-':
                    e = discord.Embed(
                        description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                else:
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=fetch_data
                    )
                    msg = await ctx.send(embed=embed)
                    clan_tag = coc.utils.correct_tag(clan_tag)
                    if not utils.is_valid_tag(clan_tag):
                        embed = discord.Embed(title="Error",
                                              description="You didn't give me a proper tag! Please check your tag!",
                                              colour=error_colour)
                        await ctx.send(embed=embed)
                        return

                    try:
                        war = await self.bot.coc.get_current_war(clan_tag)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=error_colour)
                            await msg.edit(embed=embed)
                            return
                    message = await war_attack(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=message)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return


def setup(bot):
    bot.add_cog(War(bot))