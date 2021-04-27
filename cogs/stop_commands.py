from datetime import datetime

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.error_handler import custom_error_handler


class SetupStop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
            return False
        return True

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.MissingRequiredArgument):
            embed = ctx.error_helper.error_embed(description=f"**Clan Tag is a required argument which is missing. "
                                                             f"Please provide the Clan Tag!**\n**Correct way - "
                                                             f"{ctx.prefix}{ctx.command.qualified_name} #ClanTag**")
            await ctx.send(embed=embed)
        if isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(str(error))
        if isinstance(error, commands.CheckFailure):
            return await ctx.send(str(error))
        elif isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(f"**{str(error)}**")
        elif isinstance(error, coc.HTTPException):
            return await ctx.send(f"COC API returned {error.message}. "
                                  f"If this continues then please join the support server!")
        else:
            await custom_error_handler(ctx, exception)

    @commands.group()
    @commands.has_guild_permissions(manage_guild=True)
    async def stop(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}stop are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}stop embed #CLANTAG            `\n"
                                          f"• `{ctx.prefix}stop boost #CLANTAG            `\n"
                                          f"• `{ctx.prefix}stop clanlog #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop cgboard #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop warfeed #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop donation #CLANTAG         `\n"
                                          f"• `{ctx.prefix}stop lastonline #CLANTAG       `\n"
                                          f"• `{ctx.prefix}stop donationboard #CLANTAG    `\n\n"
                                          f"Run **{ctx.prefix}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @staticmethod
    async def success_embed(ctx, clan, detail, channel):
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"Stopped {detail} in <#{channel}>"
        embed.set_thumbnail(url=clan.badge.small)
        await ctx.send(embed=embed)

    @staticmethod
    async def error_embed(ctx, clan, detail):
        embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"No {detail} is running in this server for clan **{clan.name}**"
        embed.set_thumbnail(url=clan.badge.small)
        await ctx.send(embed=embed)

    @staticmethod
    async def proper_tag_error(ctx):
        embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
        embed.description = "Looks like tag is invalid? Provide me the correct tag please!"
        await ctx.send(embed=embed)

    @staticmethod
    async def error_not_found(ctx):
        embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
        embed.description = "No clan found, Please check your tag!"
        await ctx.send(embed=embed)

    @stop.command()
    @checks.manage_guild()
    async def clanlog(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)
        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_member_log WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan log")

        query_update = "UPDATE clan_member_log SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_member_logs_tags:
            self.bot.clan_member_logs_tags.remove(clan_tag)
        await self.success_embed(ctx, clan, 'clan log', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def lastonline(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_last_online_board WHERE clan_tag = $1", clan_tag)

        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "last online board")

        query_update = "UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await self.success_embed(ctx, clan, 'last online board', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def cgboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_cg_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan games board")

        query_update = "UPDATE clan_cg_board SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_games_tags:
            self.bot.clan_games_tags.remove(clan_tag)
        await self.success_embed(ctx, clan, 'clan games board', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def embed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clanmessage WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan embed")

        query_update = "UPDATE clanmessage SET toggle = FALSE WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await self.success_embed(ctx, clan, 'clan embed', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def donationboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_donation_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_donation_board SET channel_id=NULL WHERE clan_tag = $1"
            await ctx.db.execute(query_update, clan_tag)
            await self.success_embed(ctx, clan, 'donation board', [n[1] for n in query][0])
        else:
            await self.error_embed(ctx, clan, "donation board")

    @stop.command()
    @checks.manage_guild()
    async def trophies(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_trophies_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan trophies board")

        query_update = "UPDATE clan_trophies_board SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await self.success_embed(ctx, clan, 'clan trophies board', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def warfeed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_war_feed WHERE clan_tag=$1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan war feed")

        query_update = "UPDATE clan_war_feed SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await self.success_embed(ctx, clan, 'clan war feed', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def donation(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)
        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_donation_logs WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "clan donation log")

        query_update = "UPDATE clan_donation_logs SET toggle = FALSE WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_donation_tags:
            self.bot.clan_donation_tags.remove(clan_tag)
        await self.success_embed(ctx, clan, 'clan donation log', [n[1] for n in query][0])

    @stop.command()
    @checks.manage_guild()
    async def boost(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_super_troops_board WHERE clan_tag = $1", clan_tag)

        if ctx.guild.id not in [n[0] for n in query]:
            return await self.error_embed(ctx, clan, "Clan Super Troops Board")

        query_update = "UPDATE clan_super_troops_board SET toggle = FALSE WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await self.success_embed(ctx, clan, 'Clan Super Troops Board', [n[1] for n in query][0])


def setup(bot):
    bot.add_cog(SetupStop(bot))
