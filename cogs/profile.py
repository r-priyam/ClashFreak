import asyncio
import datetime

import asyncpg
import coc
from coc import utils
import discord
from discord.ext import commands

from cogs.utils import checks


class Add(commands.Cog, name='Profile'):
    #  All the classes in this cog, their commands are mentioned over here as
    #  i am not intrested in overridding the default help very much.
    """All commands related to user profile

    **`{prefix}add base PlayerTag`**
    Links an account to user

    **`{prefix}add clan ClanTag`**
    Links a clan to user

    **`{prefix}forcelink base User PlayerTag`**
    Force links an account to user

    **`{prefix}forcelink User ClanTag`**
    Force links a clan to user

    **`{prefix}forceremove base User PlayerTag`**
    Force removes an account from the user

    **`{prefix}forceremove clan User ClanTag`**
    Force removes a clan from the user

    **`{prefix}remove base PlayerTag`**
    Removes linked account from user

    **`{prefix}remove clan ClanTag`**
    Removes linked clan from user
    """

    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def add(self, ctx):
        e = discord.Embed(title=f"Commands for {ctx.prefix}add:\n",
                          description=f"• `{ctx.prefix}add base BaseTag `\n"
                                      f"• `{ctx.prefix}add clan ClanTag `\n\n"
                                      f"Run **{ctx.prefix}help profile** for more help.\n",
                          color=discord.Color.dark_theme())
        await ctx.send(embed=e)

    @add.command()
    async def base(self, ctx, player_tag=None):
        if not player_tag:
            raise commands.BadArgument("You have not provided me the Base Tag to Link into your Profile.")

        if not utils.is_valid_tag(player_tag):
            raise commands.BadArgument("You didn't give me a proper tag! Please check your tag!")

        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            raise commands.BadArgument("Player Not Found! Please check your tag!")

        query = "SELECT user_id FROM players WHERE tag = $1 AND user_id = $2"
        fetch = await ctx.db.fetchrow(query, player_tag, ctx.author.id)

        if not fetch:
            def check(event):
                return event.author.id == ctx.author.id and event.channel == ctx.channel

            e = discord.Embed(title="Account Verification",
                              description="Please send me your COC account API token.\n"
                                          "To get your account API token follow the steps mentioned below:\n"
                                          "1. Open the Account which you are trying to link with the bot.\n"
                                          "2. **Go to Account settings and click on More Settings**\n"
                                          "3. Scroll to the **Bottom** of More Settings and click on **Show** to get "
                                          "API Token.\n"
                                          "4. Click on **Copy** and paste it here in this channel.\n"
                                          "**You have 2 minutes to complete this!**", colour=discord.Color.dark_theme())
            image = discord.File('images/token.jpg', filename="image.jpg")
            e.set_image(url="attachment://image.jpg")
            await ctx.send(file=image, embed=e)

            try:
                m = await self.bot.wait_for("message", check=check, timeout=120.0)
            except asyncio.TimeoutError:
                return await ctx.send("Time ran out, please run the command again!")

            verify = await ctx.coc.verify_player_token(player_tag, m.content.strip())
            if not verify:
                raise commands.BadArgument("Verification failed! Please cross check your account API token!")

            await ctx.db.execute("INSERT INTO players (guild_id, user_id, tag, player_name)"
                                 "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, player_tag, player.name)
            embed = discord.Embed(description=f"Successfully Linked **{player.name}** to your account!",
                                  colour=0x2ca405)
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
            await ctx.send(embed=embed)
        else:
            if ctx.author.id in [n for n in fetch]:
                raise commands.BadArgument(f"Player Tag - {player_tag} is already linked to your profile.")
            raise commands.BadArgument(f"Player Tag: {player_tag} is already linked to an user. Double check your tag, "
                                       "If you think that it's a mistake then contact the bot owner at support server.")

    @add.command()
    async def clan(self, ctx, clan_tag=None):
        if not clan_tag:
            raise commands.BadArgument("You have not provided me the Clan Tag to Link into your Profile.")

        if not utils.is_valid_tag(clan_tag):
            raise commands.BadArgument("You didn't give me a proper tag! Please check your tag!")

        query = "SELECT tag FROM clans WHERE user_id = $1 AND tag = $2"
        fetch = await ctx.db.fetch(query, ctx.author.id, coc.utils.correct_tag(clan_tag))

        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument('Clan not found, please check your tag!')

        if fetch:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** is already linked to your profile.')

        await self.bot.db.execute("INSERT INTO clans (guild_id, user_id, tag, clan_name)"
                                  "VALUES($1, $2, $3, $4)", ctx.guild.id, ctx.author.id, clan.tag, clan.name)
        embed = discord.Embed(description=f"Successfully Linked **{clan.name}({clan.tag})** to your account",
                              colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)


class Remove(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def remove(self, ctx):
        e = discord.Embed(title=f"Commands Available for {ctx.prefix}remove:\n",
                          description=f"• `{ctx.prefix}remove base #BaseTag  `\n"
                                      f"• `{ctx.prefix}remove clan #ClanTag  `\n\n"
                                      f"Run **{ctx.prefix}help profile** for more help.\n",
                          color=discord.Color.dark_theme())
        await ctx.send(embed=e)

    @remove.command()
    async def base(self, ctx, player_tag=None):
        if not player_tag:
            return await ctx.send("You haven't provided me the Player Tag to remove from your profile!")

        if not utils.is_valid_tag(player_tag):
            raise commands.BadArgument('You didn\'t gave me a proper tag! Please check your tag!')

        query = "SELECT user_id, tag FROM players WHERE user_id = $1"
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if not fetch:
            raise commands.BadArgument("No Account is linked to your profile!")

        try:
            player = await self.bot.coc.get_player(player_tag)
        except coc.NotFound:
            raise commands.BadArgument('Player not found, please check your tag!')

        if player.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{player.name}({player.tag})** isn\'t linked to your profile.')

        await self.bot.db.execute("DELETE FROM players where tag = $1 AND user_id = $2", player.tag, ctx.author.id)
        embed = discord.Embed(description=f"Successfully Removed **{player.name}({player.tag})**", colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)

    @remove.command()
    async def clan(self, ctx, clan_tag=None):
        if not clan_tag:
            return await ctx.send("You haven't provided me the Clan Tag to remove from your Profile!")

        if not utils.is_valid_tag(clan_tag):
            raise commands.BadArgument('You didn\'t gave me a proper tag! Please check your tag!')

        query = "SELECT user_id, tag FROM clans WHERE user_id = $1"
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if not fetch:
            raise commands.BadArgument("No Clan is linked to your profile!")

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument('Clan not found, please check your tag!')

        if clan.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** isn\'t linked to your profile.')

        await self.bot.db.execute("DELETE FROM clans where tag = $1 AND user_id = $2", clan.tag, ctx.author.id)
        embed = discord.Embed(description=f"Successfully Removed **{clan.name}({clan.tag})**", colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)


class ForceAdd(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def forcelink(self, ctx):
        e = discord.Embed(title=f"Commands for {ctx.prefix}forcelink:\n",
                          description=f"• `{ctx.prefix}forcelink base User BaseTag `\n"
                                      f"• `{ctx.prefix}forcelink clan User ClanTag `\n\n"
                                      f"Run **{ctx.prefix}help profile** for more help.\n",
                          color=discord.Color.dark_theme())
        await ctx.send(embed=e)

    @checks.manage_profile()
    @forcelink.command()
    async def base(self, ctx, *args):
        if len(args) != 2:
            raise commands.BadArgument('You have not provided the arguments in correct format. **Correct format is: '
                                       f'{ctx.prefix}forcelink base @user PlayerTag**')
        try:
            user = await commands.MemberConverter().convert(ctx, args[0])
        except commands.errors.MemberNotFound:
            raise commands.BadArgument(f'I can\'t find any user in this server for: {args[0]}. Please double check the '
                                       f'user detail. Make sure that you are running the command in correct format. '
                                       f'**Correct format is: {ctx.prefix}forcelink base @user PlayerTag**')

        if not coc.utils.is_valid_tag(args[1]):
            raise commands.BadArgument('You haven\'t provided me the correct player tag. Make sure that you are '
                                       'running the command in correct format. Correct format is: '
                                       f'**{ctx.prefix}forcelink base @user PlayerTag**')

        try:
            player = await ctx.coc.get_player(coc.utils.correct_tag(args[1]))
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find any player for the provided tag')

        query = """INSERT INTO players(user_id, tag) VALUES ($1, $2)"""
        try:
            await ctx.db.fetchrow(query, user.id, player.tag)
        except asyncpg.exceptions.UniqueViolationError:
            raise commands.BadArgument(f'Player tag: {player.tag} is already linked to an user. If you think that it\'s'
                                       f' a mistake then contact the bot owner at support server.')

        embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
        embed.title = player.name
        embed.url = player.share_link
        embed.description = f'Force linked the clash account to an user {user.mention}. Action carried out by ' \
                            f'{ctx.author.mention}.'
        await ctx.send(embed=embed)

    @checks.manage_profile()
    @forcelink.command()
    async def clan(self, ctx, *args):
        if len(args) != 2:
            raise commands.BadArgument('You have not provided the arguments in correct format. **Correct format is: '
                                       f'{ctx.prefix}forcelink clan @user ClanTag**')
        try:
            user = await commands.MemberConverter().convert(ctx, args[0])
        except commands.errors.MemberNotFound:
            raise commands.BadArgument(f'I can\'t find any user in this server for: {args[0]}. Please double check the '
                                       f'user detail. Make sure that you are running the command in correct format. '
                                       f'**Correct format is: {ctx.prefix}forcelink clan @user ClanTag**')

        if not coc.utils.is_valid_tag(args[1]):
            raise commands.BadArgument('You haven\'t provided me the correct clan tag. Make sure that you are '
                                       'running the command in correct format. Correct format is: '
                                       f'**{ctx.prefix}forcelink clan @user ClanTag**')

        try:
            clan = await ctx.coc.get_clan(coc.utils.correct_tag(args[1]))
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find any clan for the provided tag')

        query = "SELECT tag FROM clans WHERE user_id = $1 AND tag = $2"
        fetch = await ctx.db.fetch(query, user.id, clan.tag)

        if fetch:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** is already linked to user profile.')

        query = """INSERT INTO clans(user_id, tag) VALUES ($1, $2)"""
        await ctx.db.execute(query, user.id, clan.tag)

        embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f'Force linked the clan  to an user {user.mention}. Action carried out by ' \
                            f'{ctx.author.mention}.'
        await ctx.send(embed=embed)


class ForceRemove(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def forceremove(self, ctx):
        e = discord.Embed(title=f"Commands for {ctx.prefix}forceremove:\n",
                          description=f"• `{ctx.prefix}forceremove base User BaseTag `\n"
                                      f"• `{ctx.prefix}forceremove clan User ClanTag `\n\n"
                                      f"Run **{ctx.prefix}help profile** for more help.\n",
                          color=discord.Color.dark_theme())
        await ctx.send(embed=e)

    @checks.manage_profile()
    @forceremove.command()
    async def base(self, ctx, *args):
        if len(args) != 2:
            raise commands.BadArgument('You have not provided the arguments in correct format. **Correct format is: '
                                       f'{ctx.prefix}forceremove base @user PlayerTag**')
        try:
            user = await commands.MemberConverter().convert(ctx, args[0])
        except commands.errors.MemberNotFound:
            raise commands.BadArgument(f'I can\'t find any user in this server for: {args[0]}. Please double check the '
                                       f'user detail. Make sure that you are running the command in correct format. '
                                       f'**Correct format is: {ctx.prefix}forceremove base @user PlayerTag**')

        if not coc.utils.is_valid_tag(args[1]):
            raise commands.BadArgument('You haven\'t provided me the correct player tag. Make sure that you are '
                                       'running the command in correct format. Correct format is: '
                                       f'**{ctx.prefix}forceremove base @user PlayerTag**')

        try:
            player = await ctx.coc.get_player(coc.utils.correct_tag(args[1]))
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find any player for the provided tag')

        query = "SELECT user_id, tag FROM players WHERE user_id = $1"
        fetch = await ctx.db.fetch(query, user.id)
        if not fetch:
            raise commands.BadArgument("No Account is linked to the user profile!")

        if player.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{player.name}({player.tag})** isn\'t linked to the user profile.')

        await self.bot.db.execute("DELETE FROM players where tag = $1 AND user_id = $2", player.tag, user.id)
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
        embed.title = player.name
        embed.url = player.share_link
        embed.description = f'Force removed the clash account from an user {user.mention}. Action carried out by ' \
                            f'{ctx.author.mention}.'
        await ctx.send(embed=embed)

    @checks.manage_profile()
    @forceremove.command()
    async def clan(self, ctx, *args):
        if len(args) != 2:
            raise commands.BadArgument('You have not provided the arguments in correct format. **Correct format is: '
                                       f'{ctx.prefix}forceremove clan @user ClanTag**')
        try:
            user = await commands.MemberConverter().convert(ctx, args[0])
        except commands.errors.MemberNotFound:
            raise commands.BadArgument(f'I can\'t find any user in this server for: {args[0]}. Please double check the '
                                       f'user detail. Make sure that you are running the command in correct format. '
                                       f'**Correct format is: {ctx.prefix}forceremove clan @user ClanTag**')

        if not coc.utils.is_valid_tag(args[1]):
            raise commands.BadArgument('You haven\'t provided me the correct clan tag. Make sure that you are '
                                       'running the command in correct format. Correct format is: '
                                       f'**{ctx.prefix}forceremove clan @user ClanTag**')

        try:
            clan = await ctx.coc.get_clan(coc.utils.correct_tag(args[1]))
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find any clan for the provided tag')

        query = "SELECT user_id, tag FROM clans WHERE user_id = $1"
        fetch = await ctx.db.fetch(query, user.id)
        if not fetch:
            raise commands.BadArgument("No Clan is linked to the user profile!")

        if clan.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** isn\'t linked to the user profile.')

        await self.bot.db.execute("DELETE FROM clans where tag = $1 AND user_id = $2", clan.tag, user.id)
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f'Force removed the clan from an user {user.mention}. Action carried out by ' \
                            f'{ctx.author.mention}.'
        await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(Add(bot))
    bot.add_cog(Remove(bot))
    bot.add_cog(ForceAdd(bot))
    bot.add_cog(ForceRemove(bot))
