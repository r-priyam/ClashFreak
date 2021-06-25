import asyncio
import random
from collections import Counter
from datetime import datetime
from typing import Union

import coc
import discord
import pytz
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils import emojis
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.paginator import EmbedPages
from cogs.utils.time_danny import human_timedelta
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

        if new_prefix == ctx.prefix:
            await ctx.send(
                ctx.error_helper.error_embed(description=f"Bot prefix for this guild is already {ctx.prefix}"))
            return
        if len(new_prefix) > 10:
            await ctx.send(ctx.error_helper.error_embed(description="Prefix length must be 10 or less than 10. Try to "
                                                                    "choose a shorter prefix please."))
            return
        await self.bot.db.execute("""INSERT INTO guilds_config (guild_id, guild_prefix) VALUES ($1, $2) ON CONFLICT
                                 (guild_id) DO UPDATE SET guild_prefix = excluded.guild_prefix""",
                                  ctx.guild.id, new_prefix)
        self.bot.prefixes[ctx.guild.id] = new_prefix
        e = discord.Embed(description=f"The prefix for the bot has been changed to `{new_prefix}`.",
                          colour=0x1faaea,
                          timestamp=datetime.utcnow())
        await ctx.send(embed=e)

    @checks.is_admin()
    @commands.group(invoke_without_command=True)
    async def profilerole(self, ctx):
        e = discord.Embed(title=f"Command(s) Available for {ctx.prefix}profilerole are:\n",
                          description=f"• `{ctx.prefix}profilerole add Role `\n"
                                      f"• `{ctx.prefix}profilerole remove   `\n\n"
                                      f"Run **{ctx.prefix}help config** for more help.",
                          colour=0x00afff)
        await ctx.send(embed=e)

    @checks.is_admin()
    @profilerole.command()
    async def add(self, ctx, role_id: discord.Role = None):
        if not role_id:
            raise commands.BadArgument("You haven't provided me any prefix to change. Please provide me the new prefix")

        await self.bot.db.execute("""INSERT INTO guilds_config (guild_id, profile_managing_role) VALUES ($1, $2) 
                                    ON CONFLICT (guild_id) DO UPDATE SET profile_managing_role = 
                                    excluded.profile_managing_role""", ctx.guild.id, role_id.id)

        embed = discord.Embed(title='Success', description=f'Role: {role_id}(ID: {role_id.id}) can now Force Link and '
                                                           f'Unlink Accounts/Clans of this server members.',
                              colour=ctx.green)
        await ctx.send(embed=embed)

    @checks.is_admin()
    @profilerole.command()
    async def remove(self, ctx):

        query = """UPDATE guilds_config SET profile_managing_role = NULL WHERE guild_id = $1 AND profile_managing_role 
                   IS NOT NULL"""
        result = await self.bot.db.execute(query, ctx.guild.id)
        if result == 'UPDATE 0':
            raise commands.BadArgument('There\'s no profile role setup for this server.')

        embed = discord.Embed(title='Success', description=f'Successfully removed profile management role. Only Admins '
                                                           f'can Force Link and Unlink Accounts/Clans now.',
                              colour=ctx.green)
        await ctx.send(embed=embed)

    @commands.command()
    @checks.is_admin()
    async def resetprefix(self, ctx):
        try:
            del self.bot.prefixes[ctx.guild.id]
            await self.bot.db.execute("UPDATE guilds_config SET guild_prefix = $1 WHERE guild_id = $2", None,
                                      ctx.guild.id)
            e = discord.Embed(description="The prefix for the bot has been changed to default `+`",
                              colour=0x1faaea, timestamp=datetime.utcnow())
            await ctx.send(embed=e)
        except KeyError:
            await ctx.send(ctx.error_helper.error_embed(description='Prefix for this guild is already set to default'))

    @commands.command(aliases=['userinfo'])
    async def ui(self, ctx, target: Union[discord.Member, discord.User] = None):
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
        self.bot.disable.append(ctx.channel.id)
        e = discord.Embed(title="Success",
                          description=f"I will not respond to commands in this channel. Run `{ctx.prefix}enable` "
                                      "command to enable this channel again.", colour=0x00ff00)
        await ctx.send(embed=e)

    @commands.command()
    @checks.is_admin()
    async def enable(self, ctx):
        try:
            await self.bot.db.execute("""DELETE FROM disabled_channels where channel_id = $1""", ctx.channel.id)
            self.bot.disable.remove(ctx.channel.id)
            e = discord.Embed(title="Success", description='Channel activated successfully!', color=0x00ff00)
            await ctx.send(embed=e)
        except ValueError:
            await ctx.send(ctx.error_helper.error_embed(
                description="I can't find this channel in disabled channels..."
                            "Do make sure that it's disabled first before enabling!"))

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
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_embed WHERE guild_id=$1", ctx.guild.id)
        if clan_tag in [n[0] for n in query]:
            def check(abc):
                return abc.author.id == ctx.author.id and abc.channel == ctx.channel

            e = discord.Embed(
                description="What is your clan new requirements? Please make sure that your clan requirements "
                            "shouldn't exceed 100 Characters.",
                color=fetch_data)
            await ctx.send(embed=e)
            try:
                message = await self.bot.wait_for("message", check=check, timeout=120.0)
            except asyncio.TimeoutError:
                e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                return await ctx.send(embed=e)
            if len(message.content) > 100:
                e = discord.Embed(
                    description=f"Your requirements char length is exceeding 100. It's {len(message.content)} at the "
                                "moment.\nPlease run the command again and make sure that it shouldn't cross 100. Thank you!",
                    color=error_colour)
                return await ctx.send(embed=e)
            else:
                query_update = "UPDATE clan_embed SET requirements = $1 WHERE clan_tag = $2"
                await self.bot.db.execute(query_update, message.content, clan.tag)
                await ctx.send(embed=discord.Embed(
                    description="Clan Requirements updated. Changes will reflect in Clan Embed in the next sync!",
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

        query = """SELECT clan_ver_conf.guild_id, clan_ver_conf.clan_tag, clan_embed.channel_id AS clan_embed,
        clan_member_log.channel_id AS member_log, clan_cg_board.channel_id AS clan_games, clan_war_feed.channel_id AS
        war_feed, clan_last_online_board.channel_id AS last_online, clan_donation_board.channel_id AS donation_board,
        clan_donation_logs.channel_id AS donation_logs, clan_super_troops_board.channel_id AS super_troops FROM
        clan_ver_conf LEFT JOIN clan_embed on clan_ver_conf.clan_tag = clan_embed.clan_tag LEFT JOIN clan_member_log
        on clan_ver_conf.clan_tag = clan_member_log.clan_tag LEFT JOIN clan_cg_board on clan_ver_conf.clan_tag =
        clan_cg_board.clan_tag LEFT JOIN clan_war_feed on clan_ver_conf.clan_tag = clan_war_feed.clan_tag LEFT JOIN
        clan_last_online_board on clan_ver_conf.clan_tag = clan_last_online_board.clan_tag LEFT JOIN clan_donation_board
        on clan_ver_conf.clan_tag = clan_donation_board.clan_tag LEFT JOIN clan_super_troops_board on
        clan_ver_conf.clan_tag = clan_super_troops_board.clan_tag LEFT JOIN clan_donation_logs on
        clan_ver_conf.clan_tag = clan_donation_logs.clan_tag WHERE clan_ver_conf.guild_id = $1"""
        fetch = await ctx.bot.db.fetch(query, ctx.guild.id)

        data = {n["clan_tag"]: {'clan_embed': n['clan_embed'], 'member_logs': n['member_log'],
                                'donation_logs': n['donation_logs'], 'clan_war_feed': n['war_feed'],
                                'donations_board': n['donation_board'], 'last_online_board': n['last_online'],
                                'clan_games_board': n['clan_games'], 'super_troops_board': n['super_troops']} for n in
                fetch}

        total_embeds = []
        everyone = ctx.guild.default_role
        everyone_perms = everyone.permissions.value
        secret = Counter()
        totals = Counter()
        for channel in ctx.guild.channels:
            allow, deny = channel.overwrites_for(everyone).pair()
            perms = discord.Permissions((everyone_perms & ~deny.value) | allow.value)
            channel_type = type(channel)
            totals[channel_type] += 1
            if not perms.read_messages:
                secret[channel_type] += 1
            elif isinstance(channel, discord.VoiceChannel) and (not perms.connect or not perms.speak):
                secret[channel_type] += 1

        e = discord.Embed(timestamp=datetime.utcnow(), colour=discord.Colour.greyple())
        e.title = f'Info For {ctx.guild.name}'
        e.description = f'**Owner**\n<:crown:783289641133801472>{ctx.guild.owner}\n**Guild id**\n{ctx.guild.id}'
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon_url)
        channel_info = []
        key_to_emoji = {
            discord.TextChannel: '<:text_channel:836689730451669012>',
            discord.VoiceChannel: '<:voice_channel:836694639150628914>',
        }
        for key, total in totals.items():
            secrets = secret[key]
            try:
                emoji = key_to_emoji[key]
            except KeyError:
                continue

            if secrets:
                channel_info.append(f'{emoji} {total} ({secrets} locked)')
            else:
                channel_info.append(f'{emoji} {total}')
        e.add_field(name='Channels Stats', value='\n'.join(channel_info), inline=False)
        e.add_field(name='Clash Freak Joined', value=human_timedelta(ctx.me.joined_at), inline=False)
        e.add_field(name='Total Clans Linked', value=str(len(data.values())), inline=False)
        total_embeds.append(e)

        if not data:
            embed = ctx.error_helper.error_embed(description=f'No Clan is linked to this server. Run '
                                                             f'`{ctx.prefix}help setup` for more help!')
            total_embeds.append(embed)
        else:
            for clan_tag, info in data.items():
                clan = await self.bot.coc_events.get_clan(clan_tag)
                clan_type = ""
                if clan.type == "inviteOnly":
                    clan_type = "Invite Only"
                elif clan.type == "open":
                    clan_type = "Open"
                elif clan.type == "closed":
                    clan_type = "Closed"
                embed = discord.Embed()
                embed.title = clan.name
                embed.url = clan.share_link
                embed.set_thumbnail(url=clan.badge.url)
                embed.colour = random.choice([0x3399ff, 0x66ffcc, 0x99ccff, 0x00066cc, 0xffff99, 0x0099cc, 0x6666ff])
                embed.timestamp = datetime.utcnow()

                data_total = ""
                for automation, channel_id in info.items():
                    if channel_id is None:
                        value = '<:red:770283275246632981>'
                    else:
                        value = f"<#{channel_id}> <:green:770283297422835722>"
                    data_total += f"{automation.replace('_', ' ').title()}: {value}\n"
                embed.description = f"**Leader**\n<:crown:783289641133801472>" \
                                    f"{clan.get_member_by(role=coc.Role.leader)}\n**Clan Type**\n" \
                                    f"{emojis.clan_type_emojis[clan.type]} {clan_type}\n**Clan Location**\n" \
                                    f"{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points} " \
                                    f"<:bbt:783285680750723092>{clan.versus_points}\n\n**Automations**\n{data_total}"
                total_embeds.append(embed)
        p = EmbedPages(ctx, entries=total_embeds, per_page=1)
        await p.paginate()

    @commands.command(aliases=['tz'])
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def timezone(self, ctx, time_zone: str):
        result = timezones.get(time_zone.lower())
        if result:
            time = pytz.timezone(result)
            query = """INSERT INTO users_config (user_id, time_zone) VALUES ($1, $2) ON CONFLICT (user_id) DO UPDATE
                       SET time_zone = $2"""
            await ctx.db.execute(query, ctx.author.id, result)
            embed = discord.Embed(colour=0x53dda4)
            embed.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
            embed.description = "Timezone updated!."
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
