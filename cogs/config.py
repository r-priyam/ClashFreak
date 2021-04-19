import asyncio
from datetime import datetime
from typing import Optional

import coc
import discord
import pytz
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.timezones import timezones

error_colour = 0xb61717
fetch_data = 0x33ccff


class Config(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @checks.is_admin()
    async def prefix(self, ctx, new_prefix=None):
        if not new_prefix:
            await ctx.send(embed=discord.Embed(
                description="You haven't provided me any Prefix to change. Please provide me the new Prefix"))
            ctx.command.reset_cooldown(ctx)
            return

        pfx = await self.bot.db.fetchrow("SELECT guild_prefix FROM guilds_prefix WHERE guild_id=$1", ctx.guild.id)
        if new_prefix == ctx.prefix:
            await ctx.send(embed=discord.Embed(description=f"Bot prefix for this guild is already {ctx.prefix}"))
            return
        elif pfx is None:
            await self.bot.db.execute("""INSERT INTO guilds_prefix (guild_id, guild_prefix)VALUES ($1, $2)""",
                                      ctx.guild.id, new_prefix)
            self.bot.prefixes[ctx.guild.id] = new_prefix
            e = discord.Embed(description=f"The prefix for the bot has been changed to `{new_prefix}`.",
                              colour=0x1faaea,
                              timestamp=datetime.utcnow())
            await ctx.send(embed=e)
        else:
            await self.bot.db.execute("UPDATE guilds_prefix SET guild_prefix = $1 WHERE guild_id = $2", new_prefix,
                                      ctx.guild.id)
            self.bot.prefixes[ctx.guild.id] = new_prefix
            e = discord.Embed(description=f"The prefix for the bot has been changed to `{new_prefix}`.",
                              colour=0x1faaea,
                              timestamp=datetime.utcnow())
            await ctx.send(embed=e)

    @commands.command()
    @checks.is_admin()
    async def resetprefix(self, ctx):
        pfx = await self.bot.db.fetchrow("SELECT guild_prefix FROM guilds_prefix WHERE guild_id=$1", ctx.guild.id)
        if pfx is None:
            e = discord.Embed(description="Please set a custom prefix first before deleting")
            await ctx.send(embed=e)
        else:
            try:
                del self.bot.prefixes[ctx.guild.id]
                await self.bot.db.execute("UPDATE guilds_prefix SET guild_prefix = $1 WHERE guild_id = $2", None,
                                          ctx.guild.id)
                e = discord.Embed(description=f"The prefix for the bot has been changed to default `+`",
                                  colour=0x1faaea, timestamp=datetime.utcnow())
                await ctx.send(embed=e)
            except KeyError:
                await ctx.send(embed=discord.Embed(description='Prefix for this guild is already set to default'))

    @commands.command(aliases=['userinfo'])
    async def ui(self, ctx, target: Optional[discord.Member]):
        target = target or ctx.author
        query_player = await self.bot.db.fetch("SELECT tag from players where user_id = $1", target.id)
        query_clan = await self.bot.db.fetch("SELECT tag from clans where user_id = $1", target.id)
        player_tag = [n[0] for n in query_player]
        clan_tag = [o[0] for o in query_clan]
        total_accounts = ""
        total_clan = ""

        for idx, a in enumerate(player_tag):
            player = await self.bot.coc.get_player(a)
            total_accounts += f'`{idx + 1} {player.name:<16} {player.tag:<12}`\n'

        for idx, b in enumerate(clan_tag):
            clan = await self.bot.coc.get_clan(b)
            total_clan += f'`{idx + 1} {clan.name:<16} {clan.tag:<12}`\n'

        url = ""
        if target.avatar:
            url = target.avatar_url

        if not query_clan and not query_player:
            e = discord.Embed(description="No Clan or Base linked...try adding one first?", colour=0x007acc)
            await ctx.send(embed=e)
        elif not query_player:
            e = discord.Embed(colour=0x007acc)
            e.add_field(name='Clans Linked', value=total_clan, inline=False)
            e.set_author(name=target.name, icon_url=url)
            e.set_footer(text='No Account linked..try adding some?')
            await ctx.send(embed=e)
        elif not query_clan:
            e = discord.Embed(colour=0x007acc)
            e.add_field(name='Accounts Linked', value=total_accounts, inline=False)
            e.set_author(name=target.name, icon_url=url)
            e.set_footer(text='No Clan linked..try adding some?')
            await ctx.send(embed=e)
        else:
            e = discord.Embed(colour=0x007acc)
            e.add_field(name='Accounts Linked', value=total_accounts, inline=False)
            e.add_field(name='Clans Linked', value=total_clan, inline=False)
            e.set_author(name=target.name, icon_url=url)
            await ctx.send(embed=e)

    @commands.command()
    @checks.is_admin()
    async def disable(self, ctx):
        await self.bot.db.execute(
            """INSERT INTO disabled_channels (guild_id, user_id, channel_id)VALUES ($1, $2, $3)""",
            ctx.guild.id, ctx.author.id, ctx.channel.id)
        self.bot.disable.insert(0, ctx.channel.id)
        e = discord.Embed(title="Success",
                          description=f"I will not respond to commands in this channel. Run `{ctx.prefix}enable` command to enable this channel again.",
                          colour=0x00ff00)
        await ctx.send(embed=e)

    @commands.command()
    @checks.is_admin()
    async def enable(self, ctx):
        try:
            await self.bot.db.execute("""DELETE FROM disabled_channels where channel_id=$1""", ctx.channel.id)
            self.bot.disable.remove(ctx.channel.id)
            e = discord.Embed(title="Success", description='Channel activated successfully!', color=0x00ff00)
            await ctx.send(embed=e)
        except ValueError:
            e = discord.Embed(title="Error",
                              description="I can't find this channel in disabled channels...Do make sure that it's disabled first before enabling!",
                              color=0xff3300)
            await ctx.send(embed=e)

    @commands.command()
    @checks.manage_guild()
    async def requirements(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to update Clan requirements for!",
                colour=0xb61717)
            await ctx.send(embed=embed)
            return
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=0xb61717)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=0xb61717)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT clan_tag FROM clanmessage WHERE guild_id=$1", ctx.guild.id)
        if clan_tag in [n[0] for n in query]:
            def check(abc):
                return abc.author.id == ctx.author.id and abc.channel == ctx.channel

            e = discord.Embed(
                description="What is your clan new requirements? Please make sure that your clan requirements shouldn't exceed 100 Characters.",
                color=fetch_data)
            await ctx.send(embed=e)
            try:
                message = await self.bot.wait_for("message", check=check, timeout=120.0)
            except asyncio.TimeoutError:
                e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                return await ctx.send(embed=e)
            if len(message.content) > 100:
                e = discord.Embed(
                    description=f"Your requirements char length is exceeding 100. It's {len(message.content)} at the moment.\n"
                                f"Please run the command again and make sure that it shouldn't cross 100. Thank you :smiley:",
                    color=error_colour)
                return await ctx.send(embed=e)
            else:
                query_update = "UPDATE clanmessage SET requirements = $1 WHERE clan_tag = $2"
                await self.bot.db.execute(query_update, message.content, clan.tag)
                await ctx.send(embed=discord.Embed(
                    description="Clan Requirements updated..Changes will reflect in Clan Embed message in the next sync!",
                    color=fetch_data))
                return
        else:
            await ctx.send(embed=discord.Embed(
                description=f"I can't find any clan embed with {clan_tag} in this server. Please check your tag!",
                color=error_colour))

    @commands.command(aliases=['si'])
    async def serverinfo(self, ctx):
        if not ctx.guild.chunked:
            async with ctx.typing():
                await ctx.guild.chunk(cache=True)

        query_embed = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clanmessage WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_member_log = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_member_log WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_cg = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_war = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_war_feed WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_last_online = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_last_online_board WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_donation = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_donation_board WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        query_donation_logs = await self.bot.db.fetch(
            """SELECT clan_name, clan_tag, channel_id from clan_donation_logs WHERE channel_id IS NOT NULL AND guild_id=$1""",
            ctx.guild.id)
        total_clans = await self.bot.db.fetch("""SELECT clan_name, clan_tag from clan_ver_conf where guild_id=$1""",
                                              ctx.guild.id)

        embed_data = {n["clan_tag"]: n["channel_id"] for n in query_embed}
        member_log_data = {n["clan_tag"]: n["channel_id"] for n in query_member_log}
        cg_data = {n["clan_tag"]: n["channel_id"] for n in query_cg}
        war_data = {n["clan_tag"]: n["channel_id"] for n in query_war}
        last_online_data = {n["clan_tag"]: n["channel_id"] for n in query_last_online}
        donation_data = {n["clan_tag"]: n["channel_id"] for n in query_donation}
        donation_logs_data = {n["clan_tag"]: n["channel_id"] for n in query_donation_logs}
        embed = discord.Embed(title=f"{ctx.guild.name}({ctx.guild.id})",
                              description=f"Owner - {ctx.guild.owner.mention}",
                              colour=0x7289da,
                              timestamp=datetime.utcnow())
        for x in [n[1] for n in total_clans]:

            embed_id = embed_data.get(x)
            if embed_id:
                embed_id = f'<#{embed_id}>'
            embed_id = embed_id

            donation_log_id = donation_logs_data.get(x)
            if donation_log_id:
                donation_log_id = f'<#{donation_log_id}>'
            donation_log_id = donation_log_id

            member_log_id = member_log_data.get(x)
            if member_log_id:
                member_log_id = f'<#{member_log_id}>'
            member_log_id = member_log_id

            cg_id = cg_data.get(x)
            if cg_id:
                cg_id = f'<#{cg_id}>'
            cg_id = cg_id

            war_id = war_data.get(x)
            if war_id:
                war_id = f'<#{war_id}>'
            war_id = war_id

            last_online_id = last_online_data.get(x)
            if last_online_id:
                last_online_id = f'<#{last_online_id}>'
            last_online_id = last_online_id

            donation_id = donation_data.get(x)
            if donation_id:
                donation_id = f'<#{donation_id}>'
            donation_id = donation_id
            clan = await self.bot.coc.get_clan(x)
            data = f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n" \
                   f"Clan Embed - {embed_id}\n" \
                   f"Clan War Feed - {war_id}\n" \
                   f"Clan Member Log - {member_log_id}\n" \
                   f"Clan Games Board - {cg_id}\n" \
                   f"Clan Donation Log - {donation_log_id}\n" \
                   f"Clan Donation Board - {donation_id}\n" \
                   f"Clan Last Online Board - {last_online_id}\n\n"
            embed.add_field(name='\u200b', value=f'{data}', inline=False)
        embed.set_footer(text=f"Total Clans - {len([n[0] for n in total_clans])}")
        if ctx.guild.icon:
            embed.set_thumbnail(url=ctx.guild.icon_url)
        await ctx.send(embed=embed)

    @commands.command(aliases=['tz'])
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def timezone(self, ctx, time_zone: str):
        result = timezones.get(time_zone.lower())
        if result:
            time = pytz.timezone(result)
            query = """INSERT INTO users_config (user_id, time_zone) VALUES ($1, $2) ON CONFLICT (user_id) DO UPDATE
                            SET time_zone = $2
                        """
            await ctx.db.execute(query, ctx.author.id, result)
            embed = discord.Embed(colour=0x53dda4)
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
            embed.description = f"Timezone updated!."
            embed.add_field(name="Timezone", value=datetime.now(time).strftime("%Z"), inline=False)
            embed.add_field(name="UTC Offset", value=datetime.now(time).strftime("%z"), inline=False)
            embed.add_field(name="Current Time", value=datetime.now(time).strftime("%c"), inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("I can't find the location/timezone or country. Be more precise please..")

    @timezone.error
    async def zone_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.MissingRequiredArgument):
            return await ctx.send("Timezone/Country/Location is a required argument..Re run the command again with it!")
        else:
            await custom_error_handler(ctx, exception)


def setup(bot):
    bot.add_cog(Config(bot))
