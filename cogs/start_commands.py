from __future__ import annotations

import discord
from discord.ext import commands

from bot import ClashFreak
from cogs.utils import checks


class Setup(commands.Cog):
    #  this is a fake cog to send the start and stop commands at once in help.
    """Automation related commands to make things automatic."""

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="automation", id=880319875434840064)


class StartCommands(commands.Cog, name="Start"):
    """All commands related to start the automations

    **`{prefix}start embed ClanTag`**
    Starts the live updating clan promotional embed in the channel where command was ran

    **`{prefix}start clanlog ClanTag`**
    Starts the clan member logs in the channel where command was ran

    **`{prefix}start cgboard ClanTag`**
    Starts the clan games board in the channel where command was ran

    **`{prefix}start warfeed ClanTag`**
    Starts the clan war feed in the channel where command was ran

    **`{prefix}start donation ClanTag`**
    Starts the clan donation logs in the channel where command was ran

    **`{prefix}start boost ClanTag`**
    Starts the clan super troops board in the channel where command was ran

    **`{prefix}start lastonline ClanTag`**
    Starts the clan estimated last online board in the channel where command was ran

    **`{prefix}start donationboard ClanTag`**
    Starts the clan donation board in the channel where command was ran
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @commands.group()
    @commands.cooldown(3, 20, commands.BucketType.user)
    async def start(self, ctx):
        """All commands related to start the automations"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("Start")

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def embed(self, ctx):
        """Starts the live updating clan promotional embed in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per hour`
        <:02:813839266630467604>`Shows all the basic information related to a clan`
        <:03:813839266554970142>`Can change clan requirements anytime`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start embed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def clanlog(self, ctx):
        """Starts the clan member logs in the channel where command was ran.

        **Key Feature**
        <:01:813839265876148224>`Get basic info of a member when they leave/join`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start clanlog #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def lastonline(self, ctx):
        """Starts the clan estimated last online board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows all the estimated last online of a member`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command(hidden=True)
    @checks.manage_guild()
    @checks.text_channel_only()
    async def trophies(self, ctx):
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donationboard(self, ctx):
        """Starts the clan donation board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per hour`
        <:02:813839266630467604>`Donation/Receive won't reset if a player leave and join clan`
        <:03:813839266554970142>`Get new board per season`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start donationboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def cgboard(self, ctx):
        """Starts the clan games board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows the 98% accurate clan games points`
        <:03:813839266554970142>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start cgboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def warfeed(self, ctx):
        """Starts the clan war feed in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows the war stats with clans rosters`
        <:03:813839266554970142>`Get missed attacks list when war ends`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start warfeed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donation(self, ctx):
        """Starts the clan donation logs in the channel where command was ran.

        **Key Feature**
        <:01:813839265876148224>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start donation #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )

    @start.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def boost(self, ctx):
        """Starts the clan super troops board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 2 hours`
        <:02:813839266630467604>`Shows the active super troops of clan members`
        <:03:813839266554970142>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start boost #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(
            "This command is deprecated. Please use the `/start` command instead. If you don't see slash commands in "
            "server then please authorize the bot again with this link - "
            "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208)"
        )


async def setup(bot):
    await bot.add_cog(StartCommands(bot))
    await bot.add_cog(Setup(bot))
