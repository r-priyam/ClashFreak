from __future__ import annotations

import discord
from discord.ext import commands

from bot import ClashFreak
from cogs.utils import checks
from cogs.utils.converters import ClanConverter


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

    @staticmethod
    async def success_embed(ctx, clan, detail, channel):
        embed = discord.Embed(colour=ctx.green)
        embed.description = f"Stopped {detail} in <#{channel}> for clan **[{clan.name}]({clan.share_link})**"
        embed.set_author(name=clan.name, icon_url=clan.badge.url)
        await ctx.send(embed=embed)

    @staticmethod
    async def not_found_error(ctx, clan, detail):
        embed = discord.Embed(colour=ctx.red)
        embed.description = f"No {detail} is running in this server for clan **[{clan.name}]({clan.share_link})**"
        embed.set_author(name=clan.name, icon_url=clan.badge.url)
        await ctx.send(embed=embed)

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def clanlog(self, ctx, clan: ClanConverter = None):
        """Stops the clan member logs in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop clanlog #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_member_log WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Member Logs")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Member Logs")

        query = """UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        if clan.tag in self.bot.clan_member_logs_tags:
            self.bot.clan_member_logs_tags.remove(clan.tag)
        await self.success_embed(ctx, clan, "Clan Member Logs", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def lastonline(self, ctx, clan: ClanConverter = None):
        """Stops the last online board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_last_online_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)

        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Last Online Board")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Last Online Board")

        query = """UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        await self.success_embed(ctx, clan, "Clan Last Online Board", fetch["channel_id"])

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

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_cg_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)

        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Games Board")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Games Board")

        query = """UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        if clan.tag in self.bot.clan_games_tags:
            self.bot.clan_games_tags.remove(clan.tag)
        await self.success_embed(ctx, clan, "Clan Games Board", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def embed(self, ctx, clan: ClanConverter = None):
        """Stops the clan promotional embed in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop embed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_embed WHERE clan_tag=$1 AND channel_id IS NOT NULL"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Promotional Embed")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Promotional Embed")

        query = """UPDATE clan_embed SET toggle = FALSE WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        await self.success_embed(ctx, clan, "Clan Promotional Embed", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donationboard(self, ctx, clan: ClanConverter = None):
        """Stops the donation board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop donationboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_donation_board WHERE clan_tag=$1 AND channel_id IS NOT NULL"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Donation Board")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Donation Board")

        query = """UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        await self.success_embed(ctx, clan, "Clan Donation Board", fetch["channel_id"])
        if clan.tag in self.bot.donation_board_tags:
            self.bot.donation_board_tags.remove(clan.tag)

    @stop.command(hidden=True)
    @checks.manage_guild()
    @checks.text_channel_only()
    async def trophies(self, ctx, clan: ClanConverter = None):
        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_trophies_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Trophies Board")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Trophies Board")

        query_update = """UPDATE clan_trophies_board SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query_update, clan.tag)
        await self.success_embed(ctx, clan, "Clan Trophies Board", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def warfeed(self, ctx, clan: ClanConverter = None):
        """Stops the war feed in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop war feed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_war_feed WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan War Feed")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan War Feed")

        query_update = """UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1"""
        await ctx.db.execute(query_update, clan.tag)
        await self.success_embed(ctx, clan, "Clan War Feed", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def donation(self, ctx, clan: ClanConverter = None):
        """Stops the donation logs in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_donation_logs WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Donation Logs")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Donation Logs")

        query = """UPDATE clan_donation_logs SET toggle = FALSE WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        if clan.tag in self.bot.clan_donation_tags:
            self.bot.clan_donation_tags.remove(clan.tag)
        await self.success_embed(ctx, clan, "Clan Donation Logs", fetch["channel_id"])

    @stop.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    async def boost(self, ctx, clan: ClanConverter = None):
        """Stops the super troops board in the server if enabled for the clan.

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}stop boost #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument("Clan Tag is a required argument which is missing. Run the command with it.")

        query = """SELECT guild_id, channel_id FROM clan_super_troops_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if not fetch:
            return await self.not_found_error(ctx, clan, "Clan Super Troops Board")

        if fetch and ctx.guild.id != fetch["guild_id"]:
            return await self.not_found_error(ctx, clan, "Clan Super Troops Board")

        query = """UPDATE clan_super_troops_board SET toggle = FALSE WHERE clan_tag = $1"""
        await ctx.db.execute(query, clan.tag)
        await self.success_embed(ctx, clan, "Clan Super Troops Board", fetch["channel_id"])


async def setup(bot):
    await bot.add_cog(StopCommands(bot))
