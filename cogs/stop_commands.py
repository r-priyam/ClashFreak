import textwrap
import traceback
from datetime import datetime

import coc
import discord
from coc import utils
from discord.ext import commands

import secrets
from cogs.utils import checks

error_colour = 0xff3333


class SetupStop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
            return False
        return True

    @commands.group()
    @commands.has_guild_permissions(manage_guild=True)
    async def stop(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}stop are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}stop embed #CLANTAG            `\n"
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
    def success_embed(clan, detail, channel):
        embed = discord.Embed(colour=0x6c983e, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"Stopped {detail} in <#{channel}>"
        embed.set_thumbnail(url=clan.badge.small)
        return embed

    @staticmethod
    def error_embed(clan, detail):
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"No {detail} is running in this server for clan **{clan.name}**"
        embed.set_thumbnail(url=clan.badge.small)
        return embed

    @staticmethod
    def proper_tag_error():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "Looks like tag is invalid? Provide me the correct tag please!"
        return embed

    @staticmethod
    def error_not_found():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "No clan found, Please check your tag!"
        return embed

    @stop.command()
    @checks.manage_guild()
    async def clanlog(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())
        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_member_log WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan log"))

        query_update = "UPDATE clan_member_log SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_member_logs_tags:
            self.bot.clan_member_logs_tags.remove(clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan log', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def lastonline(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_last_online_board WHERE clan_tag = $1", clan_tag)

        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "last online board"))

        query_update = "UPDATE clan_cg_board SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.last_online_tags:
            self.bot.last_online_tags.remove(clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'last online board', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def cgboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_cg_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan games board"))

        query_update = "UPDATE clan_cg_board SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_games_tags:
            self.bot.clan_games_tags.remove(clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan games board', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def embed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clanmessage WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan embed"))

        query_update = "UPDATE clanmessage SET toggle = FALSE WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan embed', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def donationboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_donation_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_donation_board SET channel_id=NULL WHERE clan_tag = $1"
            await ctx.db.execute(query_update, clan_tag)
            await ctx.send(embed=self.success_embed(clan, 'donation board', [n[1] for n in query][0]))
        else:
            await ctx.send(embed=self.error_embed(clan, "donation board"))

    @stop.command()
    @checks.manage_guild()
    async def trophies(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_trophies_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan trophies board"))

        query_update = "UPDATE clan_trophies_board SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan trophies board', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def warfeed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())

        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_war_feed WHERE clan_tag=$1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan war feed"))

        query_update = "UPDATE clan_war_feed SET channel_id=NULL WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan war feed', [n[1] for n in query][0]))

    @stop.command()
    @checks.manage_guild()
    async def donation(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await ctx.send(embed=self.proper_tag_error())
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send(embed=self.error_not_found())
        query = await ctx.db.fetch(
            "SELECT guild_id, channel_id FROM clan_donation_logs WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id not in [n[0] for n in query]:
            return await ctx.send(embed=self.error_embed(clan, "clan donation log"))

        query_update = "UPDATE clan_donation_logs SET toggle = FALSE WHERE clan_tag = $1"
        await ctx.db.execute(query_update, clan_tag)
        if clan_tag in self.bot.clan_donation_tags:
            self.bot.clan_donation_tags.remove(clan_tag)
        await ctx.send(embed=self.success_embed(clan, 'clan donation log', [n[1] for n in query][0]))

    @stop.error
    @embed.error
    @clanlog.error
    @cgboard.error
    @warfeed.error
    @donation.error
    @lastonline.error
    @donationboard.error
    async def start_error_handler(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.MissingRequiredArgument):
            return await ctx.send(
                f"**Clan Tag is a required argument which is missing. Please provide the Clan Tag!**\n"
                f"**Correct way - {ctx.prefix}{ctx.command.qualified_name} #ClanTag**")
        if isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(str(error))
        if isinstance(error, commands.CheckFailure):
            return await ctx.send(str(error))
        else:
            await ctx.send(
                embed=discord.Embed(description="Oh! looks like something is wrong. I have reported it to the bot "
                                                "owner. Feel free to join Support Server - https://discord.gg/wCa7raUdHU",
                                    colour=0xff3333))

            e = discord.Embed(title='Command Error', colour=0xff3333)
            e.add_field(name='Name', value=ctx.command.qualified_name)
            e.add_field(name='Author', value=f'{ctx.author} (ID: {ctx.author.id})')

            fmt = f'Channel: {ctx.channel} (ID: {ctx.channel.id})'
            if ctx.guild:
                fmt = f'{fmt}\nGuild: {ctx.guild} (ID: {ctx.guild.id})'

            e.add_field(name='Location', value=fmt, inline=False)
            e.add_field(name='Content', value=textwrap.shorten(ctx.message.content, width=512))

            exc = ''.join(
                traceback.format_exception(type(error), error, error.__traceback__, chain=False))
            e.description = f'```py\n{exc}\n```'
            e.timestamp = datetime.utcnow()
            if not secrets.live:
                return await ctx.send(embed=e)
            await ctx.bot.error_webhook.send(embed=e)


def setup(bot):
    bot.add_cog(SetupStop(bot))
