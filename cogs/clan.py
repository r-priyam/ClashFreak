import discord
from discord.ext import commands

from core import ClashFreak

message = (
    "This command is deprecated. Please use the `{command_name}` command instead. If you don't see slash commands in "
    "server then please authorize the bot again with this link - "
    "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208"
)


class Clan(commands.Cog):
    """Clan related commands.

    **`{prefix}badge`**
    Gives the clan badge in the high quality image format

    **`{prefix}clan`**
    Tells you the clan general information including the clan composition(roster)

    **`{prefix}compo`**
    Gives the clan current Town Hall roster in the embed format with the average count

    **`{prefix}donations`**
    Tells you about the clan members donations/receives

    **`{prefix}heroes`**
    Tells you about the heroes levels of clan members

    **`{prefix}players`**
    Gives you a embed list of clan members with their league badge, town hall and tag

    **`{prefix}trophies`**
    Tells you about the clan members current trophies with attack/defence wins

    **`{prefix}super troops`**
    Get a list of clan players with active super troops

    **`{prefix}summary donations`**
    Gives the top 10 donator/receiver for all the clans linked in a server.
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="clans", id=880316089165295647)

    @commands.command()
    async def compo(self, ctx):
        """Gives the clan current Town Hall roster in the embed format with the average count.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}compo`
        <:02:813801187992141824>`{prefix}compo #2RUYVJVU`
        <:03:813801187882172466>`{prefix}compo Nick_`
        <:04:813801188809375764>`{prefix}compo @Nick_#8044`
        <:05:813801189417156638>`{prefix}compo 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/compo'))

    @commands.command()
    async def clan(self, ctx):
        """Tells you the clan general information including the clan composition(roster).

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}clan`
        <:02:813801187992141824>`{prefix}clan #2RUYVJVU`
        <:03:813801187882172466>`{prefix}clan Nick_`
        <:04:813801188809375764>`{prefix}clan @Nick_#8044`
        <:05:813801189417156638>`{prefix}clan 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/clan'))

    @commands.command()
    async def players(self, ctx):
        """Gives you a embed list of clan members with their league badge, town hall and tag.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}players`
        <:02:813801187992141824>`{prefix}players #2RUYVJVU`
        <:03:813801187882172466>`{prefix}players Nick_`
        <:04:813801188809375764>`{prefix}players @Nick_#8044`
        <:05:813801189417156638>`{prefix}players 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/players'))

    @commands.command()
    async def donations(self, ctx):
        """Tells you about the clan members donations/receives.
        React on the bot emoji reaction to get it in ascending order.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}donations`
        <:02:813801187992141824>`{prefix}donations #2RUYVJVU`
        <:03:813801187882172466>`{prefix}donations Nick_`
        <:04:813801188809375764>`{prefix}donations @Nick_#8044`
        <:05:813801189417156638>`{prefix}donations 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/donations'))

    @commands.command()
    async def heroes(self, ctx):
        """Tells you about the heroes levels of clan members.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}heroes`
        <:02:813801187992141824>`{prefix}heroes #2RUYVJVU`
        <:03:813801187882172466>`{prefix}heroes Nick_`
        <:04:813801188809375764>`{prefix}heroes @Nick_#8044`
        <:05:813801189417156638>`{prefix}heroes 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/heroes'))

    @commands.command()
    async def trophies(self, ctx):
        """Tells you about the clan members current trophies with attack/defence wins.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}trophies`
        <:02:813801187992141824>`{prefix}trophies #2RUYVJVU`
        <:03:813801187882172466>`{prefix}trophies Nick_`
        <:04:813801188809375764>`{prefix}trophies @Nick_#8044`
        <:05:813801189417156638>`{prefix}trophies 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/trophies'))

    @commands.command()
    async def badge(self, ctx):
        """Gives the clan badge in the high quality image format.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}badge`
        <:02:813801187992141824>`{prefix}badge #2RUYVJVU`
        <:03:813801187882172466>`{prefix}badge Nick_`
        <:04:813801188809375764>`{prefix}badge @Nick_#8044`
        <:05:813801189417156638>`{prefix}badge 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/badge'))

    @commands.group()
    async def super(self, ctx):
        """Tells you about the active super troops of clan members."""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name='/supertroops'))

    @super.command()
    async def troops(self, ctx):
        """Tells you about the active super troops of clan members.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked a clan).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}super troops`
        <:02:813801187992141824>`{prefix}super troops #2RUYVJVU`
        <:03:813801187882172466>`{prefix}super troops Nick_`
        <:04:813801188809375764>`{prefix}super troops @Nick_#8044`
        <:05:813801189417156638>`{prefix}super troops 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/supertroops'))

    @commands.group()
    async def summary(self, ctx):
        """All commands related to summary"""

        if ctx.invoked_subcommand is None:
            await ctx.send(message.format(command_name='/summarydonations'))

    @summary.command(name="donations")
    @commands.cooldown(1, 300, commands.BucketType.user)
    async def _donations(self, ctx):
        """Gives the top 10 donator/receiver for all the clans linked
        in a server.

        **Arguments**
        :red_envelope: **No required argument.**

        **Example**
        :small_blue_diamond: `{prefix}summary donations`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/summarydonations'))


async def setup(bot):
    await bot.add_cog(Clan(bot))
