from __future__ import annotations

from discord.ext import commands

from core import ClashFreak
from cogs.utils import checks
from cogs.utils.converters import ClanConverter

message = (
    "This command is deprecated. Please use the `/stop` command instead. If you don't see slash commands in "
    "server then please authorize the bot again with this link - "
    "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208"
)


class StopCommands(commands.Cog, name="Stop"):
    """All commands related to stop the automations

    **`{prefix}stop embed ClanTag`**
    Stops the clan promotional embed in the server if enabled for the clan

    **`{prefix}stop clanlog ClanTag`**
    Stops the clan member logs in the server if enabled for the clan

    **`{prefix}stop cgboard ClanTag`**
    Stops the clan games board in the server if enabled for the clan

    **`{prefix}stop warfeed ClanTag`**
    Stops the war feed in the server if enabled for the clan

    **`{prefix}stop donation ClanTag`**
    Stops the donation logs in the server if enabled for the clan

    **`{prefix}stop boost ClanTag`**
    Stops the super troops board in the server if enabled for the clan

    **`{prefix}stop lastonline ClanTag`**
    Stops the last online board in the server if enabled for the clan

    **`{prefix}stop donationboard ClanTag`**
    Stops the donation board in the server if enabled for the clan
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @commands.group()
    async def stop(self, ctx):
        """All commands related to stop the automations"""
        if ctx.invoked_subcommand is None:
            await ctx.send_help("Stop")

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def clanlog(self, ctx):
        """Stops the clan member logs in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop clanlog #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def lastonline(self, ctx):
        """Stops the last online board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def cgboard(self, ctx, clan: ClanConverter):
        """Stops the clan games board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop cgboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def embed(self, ctx):
        """Stops the clan promotional embed in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop embed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donationboard(self, ctx):
        """Stops the donation board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop donationboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def warfeed(self, ctx):
        """Stops the war feed in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop war feed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donation(self, ctx):
        """Stops the donation logs in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def boost(self, ctx):
        """Stops the super troops board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop boost #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        await ctx.send(message)


async def setup(bot):
    await bot.add_cog(StopCommands(bot))
