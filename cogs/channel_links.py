import datetime
from typing import Optional

import coc
import discord
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.error_handler import error_handler


class ChannelLink(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @checks.manage_guild()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def link(self, ctx, clan_tag, channel: Optional[discord.TextChannel]):
        channel = channel or ctx.channel
        query = """INSERT INTO channel_link (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT (channel_id)
                   DO UPDATE set clan_tag = $3"""

        clan_tag = coc.utils.correct_tag(clan_tag)
        if not coc.utils.is_valid_tag(clan_tag):
            return await ctx.send("Looks like you have given the wrong tag? Check your tag!")

        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send("I can't find any clan with the specified clan tag. Check your tag!")

        fetch = await ctx.db.fetch("SELECT clan_tag FROM channel_link WHERE channel_id = $1", channel.id)
        if not fetch:
            await ctx.db.execute(query, ctx.guild.id, channel.id, clan.tag)
            embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"Successfully Linked {clan.name} to {channel.mention}"
            embed.set_thumbnail(url=clan.badge.small)
            await ctx.send(embed=embed)
        else:
            embed = ctx.error_helper.error_embed(description="You can only link one Clan per channel.")
            await ctx.send(embed=embed)

    @commands.command()
    @checks.manage_guild()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def unlink(self, ctx, clan_tag, channel: Optional[discord.TextChannel]):
        channel = channel or ctx.channel
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not coc.utils.is_valid_tag(clan_tag):
            return await ctx.send("Looks like you have given the wrong tag? Check your tag!")

        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await ctx.send("I can't find any clan with the specified clan tag. Check your tag!")

        query = """SELECT clan_tag FROM channel_link WHERE clan_tag = $1 AND channel_id = $2"""
        fetch = await ctx.db.fetch(query, clan.tag, channel.id)
        if not fetch:
            return await ctx.send(f"I can't find {clan.name}({clan.tag}) linked to {channel.mention}. Please make sure "
                                  f"you have linked clan first to the channel.")
        else:
            query = "DELETE FROM channel_link WHERE channel_id = $1"
            await ctx.db.execute(query, channel.id)
            embed = discord.Embed(colour=ctx.green, timestamp=datetime.datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"Successfully Removed {clan.name} from {channel.mention}"
            embed.set_thumbnail(url=clan.badge.small)
            await ctx.send(embed=embed)

    @link.error
    @unlink.error
    async def link_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, commands.MissingRequiredArgument):
            embed = ctx.error_helper.error_embed(description="Please provide me the Clan Tag too")
            await ctx.send(embed=embed)
        else:
            await error_handler(ctx, exception)


def setup(bot):
    bot.add_cog(ChannelLink(bot))
