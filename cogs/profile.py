import discord
from discord.ext import commands

from core import ClashFreak

database_message = """Unlike all the other Clash Bots <@!761457566169300992> comes with a feature to run the commands without providing the Player/Clan tags always if you have linked multiple Accounts/Clans with bot. You don't have to enter the tags always.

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
"""  # noqa: E501

message = (
    "This command is deprecated. Please use the `{command_name}` command instead. If you don't see slash commands in "
    "server then please authorize the bot again with this link - "
    "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208"
)


class Add(commands.Cog, name="Profile"):
    """Commands related to user profile.

    **`{prefix}add base PlayerTag`**
    Links an account to user

    **`{prefix}add clan ClanTag`**
    Links a clan to user

    **`{prefix}forcelink base User PlayerTag`**
    Force links an account to user

    **`{prefix}forcelink clan User ClanTag`**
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
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="members", id=782927495241662504)

    @commands.group()
    async def add(self, ctx):
        """All commands related to linking an account or clan in bot database for the user"""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name="/add ..."))

    @add.command()
    async def base(self, ctx):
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
        await ctx.send(message.format(command_name="/add player"))

    @add.command()
    async def clan(self, ctx):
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
        await ctx.send(message.format(command_name="/add clan"))

    @commands.command(help=database_message)
    async def database(self, ctx):
        await ctx.send_help("database")


class Remove(commands.Cog, name="Remove"):
    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @commands.group()
    async def remove(self, ctx):
        """All commands related to unlinking an account or clan from the bot for the user"""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name="/remove ..."))

    @remove.command()
    async def base(self, ctx):
        """UnLinks an account from the bot database.

        **Argument**
        <:don:822863655267074068>`Player Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}remove base #2RUYVJVU`
        """
        await ctx.send(message.format(command_name="/remove player"))

    @remove.command()
    async def clan(self, ctx):
        """UnLinks a clan from the bot database.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}remove clan #2RUYVJVU`
        """
        await ctx.send(message.format(command_name="/remove clan"))


class ForceAdd(commands.Cog, name="ForceAdd"):
    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @commands.group()
    async def forcelink(self, ctx):
        """All commands related to linking an account or clan forcefully to an user"""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name="/forcelink ..."))

    @forcelink.command()
    async def base(self, ctx):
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
        await ctx.send(message.format(command_name="/forcelink player"))

    @forcelink.command()
    async def clan(self, ctx):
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
        await ctx.send(message.format(command_name="/forcelink clan"))


class ForceRemove(commands.Cog, name="ForceRemove"):
    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @commands.group()
    async def forceremove(self, ctx):
        """All commands related to unlinking an account or clan forcefully from an user"""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name="/forceremove ..."))

    @forceremove.command()
    async def base(self, ctx):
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
        await ctx.send(message.format(command_name="/forceremove player"))

    @forceremove.command()
    async def clan(self, ctx):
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
        await ctx.send(message.format(command_name="/forceremove clan"))


async def setup(bot):
    await bot.add_cog(Add(bot))
    await bot.add_cog(Remove(bot))
    await bot.add_cog(ForceAdd(bot))
    await bot.add_cog(ForceRemove(bot))
