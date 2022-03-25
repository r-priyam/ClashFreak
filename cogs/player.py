import discord
from discord.ext import commands

from core import ClashFreak

message = (
    "This command is deprecated. Please use the `{command_name}` command instead. If you don't see slash commands in "
    "server then please authorize the bot again with this link - "
    "https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.commands&permissions=388208"
)


class Player(commands.Cog):
    """All the commands related to a player

    **`{prefix}player`**
    Tells you about the player, player clan and player troops

    **`{prefix}troops`**
    Tells you about the player all laboratory items and heroes

    **`{prefix}upgrades`**
    Tells you about the upgradable laboratory items and heroes
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="Barbarian", id=763014679139581953)

    @commands.command()
    async def player(self, ctx):
        """Tells you about the player, player clan and player troops.
        React on bot reactions to get the player clan and troops information respectively.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}player`
        <:02:813801187992141824>`{prefix}player #2RUYVJVU`
        <:03:813801187882172466>`{prefix}player Nick_`
        <:04:813801188809375764>`{prefix}player @Nick_#8044`
        <:05:813801189417156638>`{prefix}player 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/player'))

    @commands.command()
    async def troops(self, ctx):
        """Tells you about the player all laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}troops`
        <:02:813801187992141824>`{prefix}troops #2RUYVJVU`
        <:03:813801187882172466>`{prefix}troops Nick_`
        <:04:813801188809375764>`{prefix}troops @Nick_#8044`
        <:05:813801189417156638>`{prefix}troops 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/troops'))

    @commands.command()
    async def upgrades(self, ctx):
        """Tells you about the upgradable laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}upgrades`
        <:02:813801187992141824>`{prefix}upgrades #2RUYVJVU`
        <:03:813801187882172466>`{prefix}upgrades Nick_`
        <:04:813801188809375764>`{prefix}upgrades @Nick_#8044`
        <:05:813801189417156638>`{prefix}upgrades 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        await ctx.send(message.format(command_name='/upgrades'))


async def setup(bot):
    await bot.add_cog(Player(bot))
