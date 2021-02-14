import discord
import coc
from coc import utils
from discord.ext import commands

error_colour = 0xff3333
fetch_data = 0x33ccff


class stop_log(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="stop")
    @commands.has_guild_permissions(manage_guild=True)
    async def stop(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}stop are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed #CLANTAG            `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop clanlog #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop cgboard #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop warfeed #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop lastonline #CLANTAG       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard #CLANTAG    `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed #ABC                `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop clanlog #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop cgboard #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop warfeed #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop lastonline #ABC           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard #ABC        `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @stop.command()
    async def clanlog(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(description="Please provide the Clan Tag", colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_member_log WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_member_logs_tags.remove(clan_tag)
            query_update = "UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan Log in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"I can't find any clan log running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")

    @stop.command()
    async def lastonline(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_last_online_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query] and clan_tag in [n[0] for n in query]:
            self.bot.last_online_tags.remove(clan_tag)
            query_update = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan Last online board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(
                f"I can't find any clan last online board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")

    @stop.command()
    async def cgboard(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        elif not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_cg_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_games_tags.remove(clan_tag)
            query_update = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan games board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"I can't find any clan games board running in this server for the given clan tag ({clan_tag}). Probably try starting one first?")

    @stop.command()
    async def embed(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clanmessage WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clanmessage SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Clan Embed in {ctx.channel.mention} for {clan.name} - {clan.tag}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan embed running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def donationboard(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour))
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=discord.Embed(description="Clan Not Found! Please check your tag!", colour=error_colour))
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clan_donation_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Donation Board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan donation board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def trophies(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour))
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=discord.Embed(description="Clan Not Found! Please check your tag!", colour=error_colour))
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_trophies_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
                                        clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_trophies_board SET channel_id=NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Trophy Board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan trophy board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def warfeed(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(description="Please provide the Clan Tag", colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(description="You didn't give me a proper tag! Please check your tag!",
                                  colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clan_war_feed WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan-War Feed in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(
                f"I can't find any Clan-War Feed running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")


def setup(bot):
    bot.add_cog(stop_log(bot))