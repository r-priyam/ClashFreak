import asyncio

import coc
import discord
from coc import utils
from discord.ext import commands

error_colour = 0xff3333


class Add(commands.Cog):
    """Commands Related to Link Profile or Clan to a User Discord Account"""

    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
            return False
        return True

    @commands.group(name="add")
    async def add(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands for {ctx.prefix}add are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}add base BaseTag `\n"
                                          f"• `{ctx.prefix}add clan ClanTag `\n\n"
                                          f"Run **{ctx.prefix}help profile** for more help.\n",
                              color=0x95a5a6)
            await ctx.send(embed=e)

    @add.command(name="base", aliases=['b'])
    async def base(self, ctx, player_tag=None):
        if not player_tag:
            return await ctx.send("You have not provided me the Base Tag to Link into your Profile.")
        if not utils.is_valid_tag(player_tag):
            embed = discord.Embed(title="Error",
                                  description="You didn't give me a proper tag! Please check your tag!",
                                  colour=0xff3333)
            return await ctx.send(embed=embed)
        try:
            player_tag = coc.utils.correct_tag(player_tag)
            query = "SELECT user_id FROM players WHERE tag = $1"
            fetch = await ctx.db.fetchrow(query, player_tag)
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Player Not Found! Please check your tag!",
                                  colour=0xff3333)
            return await ctx.send(embed=embed)
        if fetch is None:
            def check(event):
                return event.author.id == ctx.author.id and event.channel == ctx.channel

            e = discord.Embed(title="Account Verification",
                              description="Please send me your COC account API token.\n"
                                          "To get your account API token follow the steps mentioned below:\n"
                                          "1. Open the Account which you are trying to link with the bot.\n"
                                          "2. **Go to Account settings and click on More Settings**\n"
                                          "3. Scroll to the **Bottom** of More Settings and click on **Show** to get API Token.\n"
                                          "4. Click on **Copy** and paste it here in this channel.\n"
                                          "**You have 2 minutes to complete this!**", colour=0x95a5a6)
            e.set_image(
                url="https://cdn.discordapp.com/attachments/761283707398258728/806937632365871134/imgonline-com-ua-twotoone-mlk95OBKpw3NOtIn.jpg")
            await ctx.send(embed=e)
            try:
                m = await self.bot.wait_for("message", check=check, timeout=120.0)
            except asyncio.TimeoutError:
                return await ctx.send("Time ran out, please run the command again!")
            verify = await ctx.coc.verify_player_token(player_tag, m.content.strip())
            if verify:
                await ctx.db.execute("INSERT INTO players (guild_id, user_id, tag, player_name)"
                                     "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, player_tag,
                                     player.name)
                embed = discord.Embed(description=f"Successfully Linked **{player.name}** to your account!",
                                      colour=0x2ca405)
                embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(title="Error",
                                      description=f"Verification failed! Please cross check your account API token!",
                                      colour=0xff3333)
                await ctx.send(embed=embed)
        else:
            if ctx.author.id in [n for n in fetch]:
                embed = discord.Embed(title="Error",
                                      description=f"Player Tag - {player_tag} is already linked to your Profile, "
                                                  f"Give me the another tag of yours to link if you have any!",
                                      colour=0xff3333)
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(title="Error",
                                      description=f"Player Tag - {player_tag} is already linked to an user. "
                                                  f"Double check your tag, If you think it's a mistake then contact the "
                                                  f"bot owner at support server.",
                                      colour=0xff3333)
                await ctx.send(embed=embed)

    @add.command(name="clan", aliases=["c"])
    async def clan(self, ctx, *, clan_tag=None):
        query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not clan_tag:
            return await ctx.send("You have not provided me the Clan Tag to Link into your Profile.")
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(title="Error",
                                  description="You didn't give me a proper tag! Please check your tag!",
                                  colour=0xff3333)
            return await ctx.send(embed=embed)

        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan Not Found! Please check your tag!",
                                  colour=0xff3333)
            return await ctx.send(embed=embed)
        if clan_tag not in [n[0] for n in query]:
            await self.bot.db.execute("INSERT INTO clans (guild_id, user_id, tag, clan_name)"
                                      "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, clan_tag, clan.name)
            embed = discord.Embed(description=f"Successfully Linked **{clan.name}** to your account",
                                  colour=0x2ca405)
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"`{clan_tag}` is already linked to your profile")


class Remove(commands.Cog):
    """Commands Related to remove Linked Profile or Clan"""

    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
            return False
        return True

    @commands.group(name="remove")
    async def remove(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}remove are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}remove base #BaseTag  `\n"
                                          f"• `{ctx.prefix}remove clan #ClanTag  `\n\n"
                                          f"Run **{ctx.prefix}help profile** for more help.\n",
                              color=0x95a5a6)
            await ctx.send(embed=e)

    @remove.command(name="base", aliases=["b"])
    async def base(self, ctx, *, player_tag=None):
        if not player_tag:
            return await ctx.send("You haven't provided me the Player Tag to remove from your Profile!")
        query = "SELECT user_id FROM players WHERE user_id = $1"
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if fetch is None:
            await ctx.send("No Player is linked to your profile!")
        else:
            player_tag = coc.utils.correct_tag(player_tag)
            if not utils.is_valid_tag(player_tag):
                embed = discord.Embed(title="Error",
                                      description="You didn't give me a proper tag! Please check your tag!",
                                      colour=0xff3333)
                return await ctx.send(embed=embed)
            try:
                player = await ctx.coc.get_player(player_tag)
            except coc.NotFound:
                embed = discord.Embed(title="Error",
                                      description="Player Not Found! Please check your tag!",
                                      colour=0xff3333)
                return await ctx.send(embed=embed)
            query = "SELECT tag FROM players WHERE user_id = $1"
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if player_tag in fetch:
                await self.bot.db.execute("DELETE FROM players where tag = $1 AND user_id = $2", player_tag,
                                          ctx.author.id)
                embed = discord.Embed(description=f"Successfully unlinked **{player.name} - {player_tag}**",
                                      colour=0x2ECC71)
                embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(title="Error",
                                      description=f"You have not provided me the **Correct Player Tag** which is linked to your profile. "
                                                  f"Provide me the Correct Player Tag to unlink.",
                                      colour=0xff3333)
                await ctx.send(embed=embed)

    @remove.command(name="clan", aliases=['c'])
    async def clan(self, ctx, *, clan_tag=None):
        if not clan_tag:
            return await ctx.send("You haven't provided me the Clan Tag to remove from your Profile!")
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = "SELECT user_id FROM clans WHERE user_id = $1"
        fetch = await ctx.db.fetchrow(query, ctx.author.id)
        if not fetch:
            await ctx.send("No Clan is linked to your profile!")
        else:
            if not utils.is_valid_tag(clan_tag):
                embed = discord.Embed(title="Error",
                                      description="You didn't give me a proper tag! Please check your tag!",
                                      colour=0xff3333)
                return await ctx.send(embed=embed)
            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                embed = discord.Embed(title="Error",
                                      description="Clan Not Found! Please check your tag!",
                                      colour=0xff3333)
                return await ctx.send(embed=embed)
            query = "SELECT tag FROM clans WHERE user_id = $1"
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if clan_tag in [n[0] for n in fetch]:
                await self.bot.db.execute("DELETE FROM clans where tag = $1 AND user_id = $2", clan_tag, ctx.author.id)
                embed = discord.Embed(description=f"Successfully Removed **{clan.name}-{clan_tag}**",
                                      colour=0x2ECC71)
                embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(title="Error",
                                      description=f"You have not provided me the **Correct Clan Tag** which is linked to your profile. "
                                                  f"Provide me the Correct Clan Tag to remove.",
                                      colour=0xff3333)
                await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(Add(bot))
    bot.add_cog(Remove(bot))
