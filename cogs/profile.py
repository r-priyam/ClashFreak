import asyncio
import datetime

import asyncpg
import coc
import discord
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.converters import ClanConverter, PlayerConverter

database_message = """Unlike all the other Clash Bots <@!761457566169300992> comes with a feature to run the commands without providing the Player/Clan tags always if you have linked multiple Accounts/Clans with bot. You don't have to enter the tags always.  # noqa: E501

You can simply use the User Friendly database feature of the bot just by mentioning the number of your accounts/clans linked position.

__For Example__:
A user has 7 Player Accounts and 3 clans linked in <@!761457566169300992> database. So to get the information of 5th account he/she can simply run:
`{prefix}player 5`
To get the information of 2nd clan he/she can simply run:
`{prefix}clan 2`

**Question.** I am getting an error saying 'No clan/player is linked at the position .. in your profile'?
Answer: Please run `{prefix}userinfo` to check the positions of your linked Accounts/Clans and then run the command accordingly.

**Note**
<:rec:783289641515089951>This database feature applies on all the **Player, Clan, War & CWL Commands**
<:rec:783289641515089951>Position number shouldn't be grater than 100 for now.

**Facing any difficulty?**
Feel free to disturb me at [Support Server](https://discord.gg/VmK3hQmysq)

**Want to help me with hosting costs?**
[Support Bot Development](https://www.patreon.com/clashfreak) Yes, Everything of bot is free but in last hosting the bot isn't free. A small contribution of yours will keep me motivated to keep adding the features in bot.

**Liked the bot?**
Feel free to share it with your mates. Run `{prefix}invite` to get the invite link.
"""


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

    @commands.group()
    async def add(self, ctx):
        """All commands related to linking an account or clan in bot database for the user"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('add')

    @add.command()
    async def base(self, ctx, player: PlayerConverter):
        """Links a Player account/base in the bot database for the easy use around while running any player commands.

        **Argument**
        <:don:822863655267074068>`Player Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}add base #2RUYVJVU`

        **Note**
        <:rec:783289641515089951>No limit on linking the number of bases. You can link as much as you want.
        <:rec:783289641515089951>User friendly database setup for the easy fetch of linked account details.
        Run `{prefix}help database` for more help.
        """

        if not player:
            raise commands.BadArgument('You have not provided me the Base Tag to link into your profile.')

        query = 'SELECT user_id FROM players WHERE tag = $1 AND user_id = $2'
        fetch = await ctx.db.fetchrow(query, player.tag, ctx.author.id)

        if not fetch:
            def check(event):
                return event.author.id == ctx.author.id and event.channel == ctx.channel

            e = discord.Embed(title='Account Verification',
                              description='Please send me your COC account API token.\n'
                                          'To get your account API token follow the steps mentioned below:\n'
                                          '1. Open the Account which you are trying to link with the bot.\n'
                                          '2. **Go to Account settings and click on More Settings**\n'
                                          '3. Scroll to the **Bottom** of More Settings and click on **Show** to get '
                                          'API Token.\n'
                                          '4. Click on **Copy** and paste it here in this channel.\n'
                                          '**You have 2 minutes to complete this!**', colour=discord.Color.dark_theme())
            image = discord.File('images/token.jpg', filename='image.jpg')
            e.set_image(url='attachment://image.jpg')
            await ctx.send(file=image, embed=e)

            try:
                m = await self.bot.wait_for('message', check=check, timeout=120.0)
            except asyncio.TimeoutError:
                return await ctx.send('Time ran out, Please run the command again!')

            verify = await ctx.coc.verify_player_token(player.tag, m.content.strip())
            if not verify:
                raise commands.BadArgument('Verification failed! Please cross check your account API token!')

            await ctx.db.execute('INSERT INTO players (guild_id, user_id, tag, player_name)'
                                 'VALUES($1, $2, $3, $4)', ctx.guild.id, ctx.author.id, player.tag, player.name)
            embed = discord.Embed(description=f'Successfully Linked **{player.name}** to your account!',
                                  colour=ctx.green)
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
            await ctx.send(embed=embed)
        else:
            if ctx.author.id in [n for n in fetch]:
                raise commands.BadArgument(f'Player Tag - {player.tag} is already linked to your profile.')
            raise commands.BadArgument(f'Player Tag: {player.tag} is already linked to an user. Double check your tag, '
                                       "If you think that it's a mistake then contact the bot owner at support server.")

    @add.command()
    async def clan(self, ctx, clan: ClanConverter):
        """Links a Clan in the bot database for the easy use around while running any clan, war, cwl commands.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}add clan #2RUYVJVU`

        **Note**
        <:rec:783289641515089951>No limit on linking the number of clans. You can link as much as you want.
        <:rec:783289641515089951>User friendly database setup for the easy fetch of linked account details.
        Run `{prefix}help database` for more help.
        """

        if not clan:
            raise commands.BadArgument('You have not provided me the Clan Tag to link into your profile.')

        query = 'SELECT tag FROM clans WHERE user_id = $1 AND tag = $2'
        fetch = await ctx.db.fetch(query, ctx.author.id, coc.utils.correct_tag(clan.tag))

        if fetch:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** is already linked to your profile.')

        await self.bot.db.execute('INSERT INTO clans (guild_id, user_id, tag, clan_name)'
                                  'VALUES($1, $2, $3, $4)', ctx.guild.id, ctx.author.id, clan.tag, clan.name)
        embed = discord.Embed(description=f'Successfully Linked **{clan.name}({clan.tag})** to your account',
                              colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)

    @commands.command(help=database_message, hidden=True)
    async def database(self, ctx):
        await ctx.send_help('database')


class Remove(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group()
    async def remove(self, ctx):
        """All commands related to unlinking an account or clan from the bot for the user"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('remove')

    @remove.command()
    async def base(self, ctx, player: PlayerConverter):
        """UnLinks an account from the bot database.

        **Argument**
        <:don:822863655267074068>`Player Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}remove base #2RUYVJVU`
        """

        if not player:
            raise commands.BadArgument("You haven't provided me the Player Tag to remove from your profile!")

        query = 'SELECT user_id, tag FROM players WHERE user_id = $1'
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if not fetch:
            raise commands.BadArgument('No Account is linked to your profile!')

        if player.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{player.name}({player.tag})** isn\'t linked to your profile.')

        await self.bot.db.execute('DELETE FROM players where tag = $1 AND user_id = $2', player.tag, ctx.author.id)
        embed = discord.Embed(description=f'Successfully Removed **{player.name}({player.tag})**', colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)

    @remove.command()
    async def clan(self, ctx, clan: ClanConverter):
        """UnLinks a clan from the bot database.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}remove clan #2RUYVJVU`
        """

        if not clan:
            raise commands.BadArgument("You haven't provided me the Clan Tag to remove from your profile!")

        query = 'SELECT user_id, tag FROM clans WHERE user_id = $1'
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if not fetch:
            raise commands.BadArgument('No Clan is linked to your profile!')

        if clan.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** isn\'t linked to your profile.')

        await self.bot.db.execute('DELETE FROM clans where tag = $1 AND user_id = $2', clan.tag, ctx.author.id)
        embed = discord.Embed(description=f'Successfully Removed **{clan.name}({clan.tag})**', colour=ctx.green)
        embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await ctx.send(embed=embed)


class ForceAdd(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group()
    async def forcelink(self, ctx):
        """All commands related to linking an account or clan forcefully to an user"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('forcelink')

    @checks.manage_profile()
    @forcelink.command()
    async def base(self, ctx, *args):
        """Links an Account/Base in the bot database forcefully.

        **Argument**
        <:don:822863655267074068>`Player Tag` - **Required**
        <:don:822863655267074068>`User` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}forcelink base @user #2RUYVJVU`

        **Required Permissions**
        <:rec:783289641515089951>Administrator
        <:rec:783289641515089951>You can also Configure a role which can bypass the check for `forceremove`.
        Run`{prefix}help profilerole add` for detailed help.

        **Note**
        <:rec:783289641515089951>No limit on linking the number of accounts. You can link as much as you want.
        <:rec:783289641515089951>User friendly database setup for the easy fetch of linked account details.
        Run `{prefix}help database` for more help.
        """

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
        """Links a Clan in the bot database forcefully.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**
        <:don:822863655267074068>`User` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}forcelink clan @user #2RUYVJVU`

        **Required Permissions**
        <:rec:783289641515089951>Administrator
        <:rec:783289641515089951>You can also Configure a role which can bypass the check for `forceremove`.
        Run`{prefix}help profilerole add` for detailed help.

        **Note**
        <:rec:783289641515089951>No limit on linking the number of clans. You can link as much as you want.
        <:rec:783289641515089951>User friendly database setup for the easy fetch of linked account details.
        Run `{prefix}help database` for more help.
        """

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

        query = 'SELECT tag FROM clans WHERE user_id = $1 AND tag = $2'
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

    @commands.group()
    async def forceremove(self, ctx):
        """All commands related to unlinking an account or clan forcefully from an user"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('add')

    @checks.manage_profile()
    @forceremove.command()
    async def base(self, ctx, *args):
        """UnLinks an account from the bot database forcefully.

        **Argument**
        <:don:822863655267074068>`Player Tag` - **Required**
        <:don:822863655267074068>`User` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}forceremove base @user #2RUYVJVU`

        **Required Permissions**
        <:rec:783289641515089951>Administrator
        <:rec:783289641515089951>You can also Configure a role which can bypass the check for `forceremove`.
        Run`{prefix}help profilerole add` for detailed help.
        """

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

        query = 'SELECT user_id, tag FROM players WHERE user_id = $1'
        fetch = await ctx.db.fetch(query, user.id)
        if not fetch:
            raise commands.BadArgument('No Account is linked to the user profile!')

        if player.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{player.name}({player.tag})** isn\'t linked to the user profile.')

        await self.bot.db.execute('DELETE FROM players where tag = $1 AND user_id = $2', player.tag, user.id)
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
        embed.title = player.name
        embed.url = player.share_link
        embed.description = f'Force removed the clash account from an user {user.mention}. Action carried out by ' \
                            f'{ctx.author.mention}.'
        await ctx.send(embed=embed)

    @checks.manage_profile()
    @forceremove.command()
    async def clan(self, ctx, *args):
        """UnLinks a clan from the bot database forcefully.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**
        <:don:822863655267074068>`User` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}forceremove clan @user #2RUYVJVU`

        **Required Permissions**
        <:rec:783289641515089951>Administrator
        <:rec:783289641515089951>You can also Configure a role which can bypass the check for `forceremove`.
        Run`{prefix}help profilerole add` for detailed help.
        """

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

        query = 'SELECT user_id, tag FROM clans WHERE user_id = $1'
        fetch = await ctx.db.fetch(query, user.id)
        if not fetch:
            raise commands.BadArgument('No Clan is linked to the user profile!')

        if clan.tag not in [n[1] for n in fetch]:
            raise commands.BadArgument(f'**{clan.name}({clan.tag})** isn\'t linked to the user profile.')

        await self.bot.db.execute('DELETE FROM clans where tag = $1 AND user_id = $2', clan.tag, user.id)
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
