import datetime

import discord
import pytz
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.converters import SetupClan
from cogs.utils.timezones import timezones


class Config(commands.Cog):
    """Handles the bot's configuration system.

    **`{prefix}disable`**
    Disables bot command in that channel where command was ran

    **`{prefix}enable`**
    Enables the bot commands in a channel if disabled previously

    **`{prefix}link ClanTag`**
    Links a Clan to the Channel

    **`{prefix}prefix NewPrefix`**
    Changes the bot default prefix for the server

    **`{prefix}profilerole add @Role`**
    Gives a role the power to use the bot forcelink and forceremove commands.

    **`{prefix}profilerole remove`**
    Removes the role from the Permissions list of using forcelink/forceremove command if configured previously

    **`{prefix}resetprefix`**
    Changes the custom prefix for server and reverts to default

    **`{prefix}edit requirements ClanTag Requirements`**
    Changes the clan requirements for `Clan Promotional Embed` if enabled in the server

    **`{prefix}edit donationboard ClanTag Type`**
    Edits the view of Clan Donation Board. By default it's view is as same as it appears in game if enabled

    **`{prefix}timezone location`**
    Sets user time zone in the bot

    **`{prefix}unlink ClanTag`**
    Unlinks a clan from the channel where command was ran.
    """

    def __init__(self, bot):
        self.bot = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="\N{GEAR}\ufe0f")

    @commands.command()
    @checks.is_admin()
    async def prefix(self, ctx, new_prefix=None):
        """Changes the bot default prefix for the server.

        **Argument**
        <:don:822863655267074068>`New Prefix` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}prefix !`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        if not new_prefix:
            raise commands.BadArgument("You haven't provided me any Prefix to change. Run the command with it.")

        if new_prefix == ctx.prefix:
            raise commands.BadArgument("Bot prefix for this guild is already {ctx.prefix}")

        if len(new_prefix) > 10:
            raise commands.BadArgument("Prefix length must be 10 or less than 10. Try to choose a shorter prefix!")

        await ctx.db.execute(
            """INSERT INTO guilds_config (guild_id, guild_prefix) VALUES ($1, $2) ON CONFLICT
                                 (guild_id) DO UPDATE SET guild_prefix = excluded.guild_prefix""",
            ctx.guild.id,
            new_prefix,
        )
        self.bot.prefixes[ctx.guild.id] = new_prefix
        e = discord.Embed(description=f"The prefix for the bot has been changed to `{new_prefix}`.", colour=ctx.green)
        await ctx.send(embed=e)

    @commands.command()
    @checks.is_admin()
    async def resetprefix(self, ctx):
        """Changes the custom prefix for server and reverts to default.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}resetprefix`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        try:
            del self.bot.prefixes[ctx.guild.id]
            await self.bot.db.execute(
                "UPDATE guilds_config SET guild_prefix = $1 WHERE guild_id = $2", None, ctx.guild.id
            )
            e = discord.Embed(description="The prefix for the bot has been changed to default `+`", colour=ctx.green)
            await ctx.send(embed=e)
        except KeyError:
            raise commands.BadArgument("Prefix for this guild is already set to default")

    @checks.is_admin()
    @commands.group(invoke_without_command=True)
    async def profilerole(self, ctx):
        """All commands related to giving a certain role the specific permission"""

        e = discord.Embed(
            title=f"Command(s) Available for {ctx.prefix}profilerole are:\n",
            description=f"• `{ctx.prefix}profilerole add Role `\n" f"• `{ctx.prefix}profilerole remove   `",
            colour=0x00AFFF,
        )
        e.set_footer(text=f"Use {ctx.prefix}help command for more help.")
        await ctx.send(embed=e)

    @checks.is_admin()
    @profilerole.command()
    async def add(self, ctx, role_id: discord.Role = None):
        """Gives a role the power to use the bot forcelink and forceremove commands.

        **Argument**
        <:don:822863655267074068>`Role` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}profilerole add @role`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        if not role_id:
            raise commands.BadArgument("You haven't provided any role to assign for profile management")

        await self.bot.db.execute(
            """INSERT INTO guilds_config (guild_id, profile_managing_role) VALUES ($1, $2)
                                    ON CONFLICT (guild_id) DO UPDATE SET profile_managing_role =
                                    excluded.profile_managing_role""",
            ctx.guild.id,
            role_id.id,
        )

        embed = discord.Embed(
            title="Success",
            description=f"Role: {role_id}(ID: {role_id.id}) can now Force Link and "
            f"Unlink Accounts/Clans of this server members.",
            colour=ctx.green,
        )
        await ctx.send(embed=embed)

    @checks.is_admin()
    @profilerole.command()
    async def remove(self, ctx):
        """Removes the role from the Permissions list of using forcelink/forceremove command if configured previously.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}profilerole remove`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        query = """UPDATE guilds_config SET profile_managing_role = NULL WHERE guild_id = $1 AND profile_managing_role
                   IS NOT NULL"""
        result = await self.bot.db.execute(query, ctx.guild.id)
        if result == "UPDATE 0":
            raise commands.BadArgument("There's no profile role setup for this server.")

        embed = discord.Embed(
            title="Success",
            description="Successfully removed profile management role. Only Admins "
            "can Force Link and Unlink Accounts/Clans now.",
            colour=ctx.green,
        )
        await ctx.send(embed=embed)

    @commands.command()
    @checks.is_admin()
    async def enable(self, ctx):
        """Enables the bot commands in a channel if disabled previously.
        This command will only work in that channel where commands was disabled.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}enable`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        try:
            await ctx.db.execute("""DELETE FROM disabled_channels where channel_id = $1""", ctx.channel.id)
            self.bot.disable.remove(ctx.channel.id)
            e = discord.Embed(title="Success", description="Channel activated successfully!", color=0x00FF00)
            await ctx.send(embed=e)
        except ValueError:
            await ctx.send(
                ctx.error_helper.error_embed(
                    description="I can't find this channel in disabled channels..."
                    "Do make sure that it's disabled first before enabling!"
                )
            )

    @commands.command()
    @checks.is_admin()
    async def disable(self, ctx):
        """Disables bot command in that channel where command was ran.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}enable`

        **Required Permission**
        <:rec:783289641515089951>Administrator
        """

        await ctx.db.execute(
            """INSERT INTO disabled_channels (guild_id, user_id, channel_id)VALUES ($1, $2, $3)""",
            ctx.guild.id,
            ctx.author.id,
            ctx.channel.id,
        )
        self.bot.disable.append(ctx.channel.id)
        e = discord.Embed(
            title="Success",
            description=f"I will not respond to commands in this channel. Run `{ctx.prefix}enable` "
            "command to enable this channel again.",
            colour=0x00FF00,
        )
        await ctx.send(embed=e)

    @commands.group()
    async def edit(self, ctx):
        """All commands related to edit the basic config of some automations"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("edit")

    @checks.manage_guild()
    @edit.command()
    async def requirements(self, ctx, clan: SetupClan = None, *, requirements: str = None):
        """Edits the clan requirements for `Clan Promotional Embed` if enabled in the server.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**
        <:don:822863655267074068>`Requirements` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}edit requirements #2RUYVJVU New requirements goes here`

        **Required Permission**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        if requirements is None:
            raise commands.BadArgument(f"You haven't provided any requirements for the clan: {clan.tag}")

        query = """SELECT * FROM clan_embed WHERE clan_tag = $1 AND guild_id = $2 AND toggle IS TRUE"""
        fetch = await ctx.db.fetchrow(query, clan.tag, ctx.guild.id)

        if not fetch:
            raise commands.BadArgument(f"I can't find any clan embed running in this server for clan: {clan.name}")

        if len(requirements) > 100:
            raise commands.BadArgument(
                f"Your requirement is exceeding the 100 character limit. It is "
                f"{len(requirements)} at the moment. Please run the command again and make sure "
                f"that it shouldn't cross 100"
            )

        query_update = """UPDATE clan_embed SET requirements = $1 WHERE clan_tag = $2"""
        await ctx.db.execute(query_update, requirements, clan.tag)
        await ctx.send(
            embed=discord.Embed(
                description="Clan Requirements updated. Changes will reflect in Clan Embed" " in the next sync!",
                color=ctx.green,
            )
        )

    @checks.manage_guild()
    @edit.command()
    async def donationboard(self, ctx, clan: SetupClan = None, toggle_type: int = None):
        """Edits the view of Clan Donation Board. By default it's view is as same as it appears in game.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**
        <:don:822863655267074068>`Type` - **Required**

        **Types**
        `0`: Default board, i.e as same as it appears in game.
        `1`: Ascending board, i.e lowest donation on top and highest in bottom.
        `2`: Descending board, i.e highest donation on top and lowest in bottom.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}edit donationboard #2RUYVJVU 0`
        <:bluearrow:783289640945713192>`{prefix}edit donationboard #2RUYVJVU 1`
        <:bluearrow:783289640945713192>`{prefix}edit donationboard #2RUYVJVU 2`

        **Required Permission**
        <:rec:783289641515089951>Manage Server
        """
        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        if toggle_type is None:
            raise commands.BadArgument(
                "Toggle type is a required argument which is missing. Run the command with it. "
                f"Check `{ctx.prefix}help {ctx.command.qualified_name}` for the help."
            )

        if toggle_type not in (0, 1, 2):
            raise commands.BadArgument(
                "Toggle type must be in between of `0-2` "
                f"Check `{ctx.prefix}help {ctx.command.qualified_name}` for the help."
            )

        query = """SELECT guild_id FROM clan_donation_board WHERE guild_id = $1 AND clan_tag = $2  AND channel_id IS
                   NOT NULL """
        fetch = await ctx.db.fetchrow(query, ctx.guild.id, clan.tag)

        if not fetch:
            raise commands.BadArgument(
                f"I can't find any clan donation board running in this server for clan: " f"{clan.name}"
            )

        query = """UPDATE clan_donation_board SET type = $1 WHERE clan_tag = $2"""
        await ctx.db.execute(query, toggle_type, clan.tag)
        await ctx.send(
            embed=discord.Embed(
                description="Donation board type updated. Changes will reflect in Clan "
                "Donation Board in the next sync!",
                color=ctx.green,
            )
        )

    @commands.command(aliases=["tz"])
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def timezone(self, ctx, time_zone: str = None):
        """Sets user time zone in the bot.

        **Argument**
        <:don:822863655267074068>`TimeZone` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}timezone Delhi`
        """

        if time_zone is None:
            raise commands.BadArgument("Timezone/Country/Location is a required argument. Run the command with it!")

        result = timezones.get(time_zone.lower())
        if result is None:
            raise commands.BadArgument("I can't find the location/timezone or country. Be more precise please..")

        time = pytz.timezone(result)
        query = """INSERT INTO users_config (user_id, time_zone) VALUES ($1, $2) ON CONFLICT (user_id) DO UPDATE
                               SET time_zone = $2"""
        await ctx.db.execute(query, ctx.author.id, result)
        embed = discord.Embed(colour=0x53DDA4)
        if ctx.author.avatar:
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar.url)
        embed.description = "Timezone updated!."
        embed.add_field(name="Timezone", value=datetime.datetime.now(time).strftime("%Z"), inline=False)
        embed.add_field(name="UTC Offset", value=datetime.datetime.now(time).strftime("%z"), inline=False)
        embed.add_field(name="Current Time", value=datetime.datetime.now(time).strftime("%c"), inline=False)
        await ctx.send(embed=embed)

    @commands.command()
    @checks.manage_guild()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def link(self, ctx, clan: SetupClan, channel: discord.TextChannel = None):
        """Links a clan in the channel.
        **This will overwrites the user 1st clan linked to profile**

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}link #2RUYVJVU`

        **Required Permission**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        channel = channel or ctx.channel
        query = """INSERT INTO channel_link (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT
                  (channel_id) DO UPDATE set clan_tag = $3"""

        fetch = await ctx.db.fetch("SELECT clan_tag FROM channel_link WHERE channel_id = $1", channel.id)
        if fetch:
            raise commands.BadArgument("You can only link one clan per channel")

        await ctx.db.execute(query, ctx.guild.id, channel.id, clan.tag)
        embed = discord.Embed(colour=ctx.green)
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"Successfully Linked {clan.name} to {channel.mention}"
        embed.set_thumbnail(url=clan.badge.small)  # type: ignore
        await ctx.send(embed=embed)

    @commands.command()
    @checks.manage_guild()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def unlink(self, ctx, clan: SetupClan, channel: discord.TextChannel = None):
        """Unlinks a clan from the channel where command was ran.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}unlink #2RUYVJVU`

        **Required Permission**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        channel = channel or ctx.channel
        query = """SELECT clan_tag FROM channel_link WHERE clan_tag = $1 AND channel_id = $2"""
        fetch = await ctx.db.fetch(query, clan.tag, channel.id)
        if not fetch:
            raise commands.BadArgument(f"I can't find {clan.name} ({clan.tag}) linked to {channel.mention}.")

        query = """DELETE FROM channel_link WHERE channel_id = $1"""
        await ctx.db.execute(query, channel.id)
        embed = discord.Embed(colour=ctx.green)
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"Successfully Removed {clan.name} from {channel.mention}"
        embed.set_thumbnail(url=clan.badge.small)  # type: ignore
        await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(Config(bot))
