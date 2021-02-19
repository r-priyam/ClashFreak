import discord
import coc
import asyncio
from discord.ext import commands
from coc import utils

error_colour = 0xb61717

class Add(commands.Cog):
    """Commands Related to Link Profile or Clan"""
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="add")
    async def add(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}add are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #BASETAG `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #CLANTAG `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #ABC     `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #ABC     `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help profile** for more help.\n",
                              color=0x00afff)
            await ctx.send(embed=e)

    @add.command(name="base", aliases=['b'])
    async def base(self, ctx, player_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not player_tag:
                e = discord.Embed(title="Error",
                                      description=f"You have not provided me the Base Tag to Link into your Profile. "
                                                  f"**The Correct Format to use this command is -**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #BASETAG `\n\n"
                                                  f"**Example**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add base/b #ABC     `",
                                      colour=0xb61717)
                await ctx.send(embed=e)
                return
            if not utils.is_valid_tag(player_tag):
                embed = discord.Embed(title="Error",
                                      description="You didn't give me a proper tag! Please check your tag!",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            try:
                player_tag = coc.utils.correct_tag(player_tag)
                query = await self.bot.db.fetchrow("SELECT user_id FROM players WHERE tag=$1", player_tag)
                player = await self.bot.coc.get_player(player_tag)
            except coc.NotFound:
                embed = discord.Embed(title="Error",
                                      description="Player Not Found! Please check your tag!",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            if query is None:
                def check(abc):
                    return abc.author.id == ctx.author.id and abc.channel == ctx.channel
                e = discord.Embed(title="Account Verification", description="Please send me your COC account API token.\n"
                                                                            "To get your account API token follow the steps mentioned below:\n"
                                                                            "1. Open the Account which you are trying to link with the bot.\n"
                                                                            "2. **Go to Account settings and click on More Settings**\n"
                                                                            "3. Scroll to the **Bottom** of More Settings and click on **Show** to get API Token.\n"
                                                                            "4. Click on **Copy** and paste it here in this channel.\n"
                                                                            "**You have 2 minutes to complete this!**", colour=0x2ca405)
                e.set_image(url="https://cdn.discordapp.com/attachments/761283707398258728/806937632365871134/imgonline-com-ua-twotoone-mlk95OBKpw3NOtIn.jpg")
                await ctx.send(embed=e)
                try:
                    m = await self.bot.wait_for("message", check=check, timeout=120.0)
                except asyncio.TimeoutError:
                    await ctx.send("Time ran out, please run the command again!")
                    return
                verify = await self.bot.coc.verify_player_token(player_tag, m.content.strip())
                if verify:
                    await self.bot.db.execute("INSERT INTO players (guild_id, user_id, tag, player_name)"
                                              "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, player_tag, player.name)
                    embed = discord.Embed(title="Success",
                                          description=f"Successfully Linked `{player.name}` to {ctx.message.author.mention}",
                                          colour=0x2ca405)
                    await ctx.send(embed=embed)
                else:
                    embed = discord.Embed(title="Error",
                                          description=f"Verification failed! Please cross check your account API token :)",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
            else:
                if ctx.author.id in [n for n in query]:
                    embed = discord.Embed(title="Error",
                                          description=f"Player Tag {player_tag} is already linked to your Profile, Please give me the another tag of yours to link :)",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
                else:
                    embed = discord.Embed(title="Error",
                                          description=f"Player Tag {player_tag} is already linked to an User. Please double check your tag",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)

    @add.command(name="clan", aliases=["c"])
    async def clan(self, ctx, *, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not clan_tag:
                embed = discord.Embed(title="Error",
                                      description=f"You have not provided me the Clan Tag to Link into your Profile. "
                                                  f"**The Correct Format to use this command is -**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/cc #CLANTAG `\n\n"
                                                  f"**Example**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #ABC     `\n\n"
                                                  f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help command name** for more help.\n",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            if not utils.is_valid_tag(clan_tag):
                embed = discord.Embed(title="Error",
                                      description="You didn't give me a proper tag! Please check your tag!",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                embed = discord.Embed(title="Error",
                                      description="Clan Not Found! Please check your tag!",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            db_tag = [n[0] for n in query]
            if clan_tag not in db_tag:
                await self.bot.db.execute("INSERT INTO clans (guild_id, user_id, tag, clan_name)"
                                          "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, clan_tag, clan.name)
                embed = discord.Embed(title="Success",
                                      description=f"Successfully Linked `{clan.name}` to {ctx.message.author.mention}",
                                      colour=0x2ca405)
                await ctx.send(embed=embed)
            else:
                await ctx.send(f"`{clan_tag}` is already linked to your profile")


class Remove(commands.Cog):
    """Commands Related to remove Linked Profile or Clan"""
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="remove")
    async def remove(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}remove are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove base/b #BASETAG  `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove clan/c #CLANTAG  `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove base/b #ABC      `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove clan/c #ABC      `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help profile** for more help.\n",
                              color=0x00afff)
            await ctx.send(embed=e)

    @remove.command(name="base", aliases=["b"])
    async def base(self, ctx, *, player_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            player_tag = coc.utils.correct_tag(player_tag)
            if not player_tag:
                embed = discord.Embed(title="Error",
                                      description=f"You have not provided me the Player Tag to Un-Link from your Profile. "
                                                  f"**The Correct Format to use this command is -**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove base/b #BASETAG  `\n\n"
                                                  f"**Example**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove base/b #ABC      `\n\n"
                                                  f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help command name** for more help.\n",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            query = await self.bot.db.fetch("SELECT user_id FROM players WHERE user_id=$1", ctx.author.id)
            if query is None:
                embed = discord.Embed(title="Error",
                                      description="No Player is Linked to your Profile. Please link one first and then try to unlink.",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
            else:
                if not utils.is_valid_tag(player_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
                    return
                try:
                    pass
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Player Not Found! Please check your tag!",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
                    return
                query_tag = await self.bot.db.fetch("SELECT tag FROM players WHERE user_id=$1", ctx.author.id)
                db_tag = [n[0] for n in query_tag]
                if player_tag in db_tag:
                    await self.bot.db.execute("DELETE FROM players where tag=$1 AND user_id=$2", player_tag, ctx.author.id)
                    embed = discord.Embed(title="Success",
                                          description=f"Successfully unlinked `{player_tag}` from `{ctx.author.name}`.",
                                          colour=0x2ECC71)
                    await ctx.send(embed=embed)
                else:
                    embed = discord.Embed(title="Error",
                                          description=f"You have not provided me the **correct tag** which is linked to your profile. "
                                                      f"Please provide me the correct tag to unlink.",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)

    @remove.command(name="clan", aliases=['c'])
    async def clan(self, ctx, *, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not clan_tag:
                embed = discord.Embed(title="Error",
                                      description=f"You have not provided me the Clan Tag to Un-Link from your Profile. "
                                                  f"**The Correct Format to use this command is -**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove clan/c #CLANTAG `\n\n"
                                                  f"**Example**\n"
                                                  f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}remove clan/c #ABC     `\n\n"
                                                  f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help command name** for more help.\n",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
                return
            query = await self.bot.db.fetchrow("SELECT user_id FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description="No Clan is Linked to your Profile. Please link one first and then try to unlink.",
                                      colour=0xb61717)
                await ctx.send(embed=embed)
            else:
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
                    return
                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan Not Found! Please check your tag!",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)
                    return
                query_tag = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                db_tag = [n[0] for n in query_tag]
                if clan_tag in db_tag:
                    await self.bot.db.execute("DELETE FROM clans where tag=$1 AND user_id=$2", clan_tag, ctx.author.id)
                    embed = discord.Embed(title="Success",
                                          description=f"Successfully unlinked `{clan.name}-{clan_tag}` from `{ctx.author.name}`.",
                                          colour=0x2ECC71)
                    await ctx.send(embed=embed)
                else:
                    embed = discord.Embed(title="Error",
                                          description=f"You have not provided me the **correct tag** which is linked to your profile. "
                                                      f"Please provide me the correct tag to unlink.",
                                          colour=0xb61717)
                    await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(Add(bot))
    bot.add_cog(Remove(bot))
