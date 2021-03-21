import discord
import coc
from coc import utils
from datetime import datetime
from discord.ext import commands

error_colour = 0xff3333


class stop_log(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="stop")
    @commands.has_guild_permissions(manage_guild=True)
    async def stop(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}stop are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}stop embed #CLANTAG            `\n"
                                          f"• `{ctx.prefix}stop clanlog #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop cgboard #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop warfeed #CLANTAG          `\n"
                                          f"• `{ctx.prefix}stop lastonline #CLANTAG       `\n"
                                          f"• `{ctx.prefix}stop donationboard #CLANTAG    `\n\n"
                                          f"**Example**\n"
                                          f"• `{ctx.prefix}stop embed #ABC                `\n"
                                          f"• `{ctx.prefix}stop clanlog #ABC              `\n"
                                          f"• `{ctx.prefix}stop cgboard #ABC              `\n"
                                          f"• `{ctx.prefix}stop warfeed #ABC              `\n"
                                          f"• `{ctx.prefix}stop lastonline #ABC           `\n"
                                          f"• `{ctx.prefix}stop donationboard #ABC        `\n\n"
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
    def tag_error():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "Please provide the clan tag!"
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
    async def clanlog(self, ctx, clan_tag=None):
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return

        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=self.proper_tag_error())
            return

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=self.error_not_found())
            return

        query = await self.bot.db.fetch("SELECT guild_id, channel_id FROM clan_member_log WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                                        clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_member_logs_tags.remove(clan_tag)
            query_update = "UPDATE clan_member_log SET channel_id=NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            await ctx.send(embed=self.success_embed(clan, 'clan log', [n[1] for n in query][0]))
        else:
            await ctx.send(embed=self.error_embed(clan, "clan log"))

    @stop.command()
    async def lastonline(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT guild_id, channel_id FROM clan_last_online_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                                            clan_tag)
            if ctx.guild.id in [n[0] for n in query] and clan_tag in [n[0] for n in query]:
                self.bot.last_online_tags.remove(clan_tag)
                query_update = "UPDATE clan_cg_board SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'last online board', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "last online board"))

    @stop.command()
    async def cgboard(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT guild_id, channel_id FROM clan_cg_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                                            clan_tag)
            if ctx.guild.id in [n[0] for n in query]:
                self.bot.clan_games_tags.remove(clan_tag)
                query_update = "UPDATE clan_cg_board SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'clan games board', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "clan games board"))

    @stop.command()
    async def embed(self, ctx, clan_tag=None):
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch(
                "SELECT guild_id, channel_id FROM clanmessage WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                clan_tag)
            if ctx.guild.id in [n[0] for n in query]:
                query_update = "UPDATE clanmessage SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'clan embed', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "clan embed"))

    @stop.command()
    async def donationboard(self, ctx, clan_tag=None):
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch(
                "SELECT guild_id, channel_id FROM clan_donation_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                clan_tag)
            if ctx.guild.id in [n[0] for n in query]:
                query_update = "UPDATE clan_donation_board SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'donation board', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "donation board"))

    @stop.command()
    async def trophies(self, ctx, clan_tag=None):
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT guild_id, channel_id FROM clan_trophies_board WHERE clan_tag=$1 AND channel_id IS NOT NULL",
                                            clan_tag)
            if ctx.guild.id in [n[0] for n in query]:
                query_update = "UPDATE clan_trophies_board SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'clan trophies board', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "clan trophies board"))

    @stop.command()
    async def warfeed(self, ctx, clan_tag=None):
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch(
                "SELECT guild_id, channel_id FROM clan_war_feed WHERE clan_tag=$1 AND channel_id IS NOT NULL", clan_tag)
            if ctx.guild.id in [n[0] for n in query]:
                query_update = "UPDATE clan_war_feed SET channel_id=NULL WHERE clan_tag = $1"
                await self.bot.db.execute(query_update, clan_tag)
                await ctx.send(embed=self.success_embed(clan, 'clan war feed', [n[1] for n in query][0]))
            else:
                await ctx.send(embed=self.error_embed(clan, "clan war feed"))

    @stop.command()
    async def donation(self, ctx, clan_tag=None):
        """
        Command to stop the donation log for a clan in channel.
        Uses - +stop donation #ClanTag
        """
        if not clan_tag:
            await ctx.send(embed=self.tag_error())
            return

        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=self.proper_tag_error())
            return

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=self.error_not_found())
            return

        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clan_donation_logs WHERE clan_tag=$1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_donation_tags.remove(clan_tag)
            query_update = "UPDATE clan_donation_logs SET toggle = FALSE WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            await ctx.send(embed=self.success_embed(clan, 'clan donation log', [n[1] for n in query][0]))
        else:
            await ctx.send(embed=self.error_embed(clan, "clan donation log"))


def setup(bot):
    bot.add_cog(stop_log(bot))