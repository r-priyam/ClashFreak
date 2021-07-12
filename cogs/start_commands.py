import asyncio
from datetime import datetime

import coc
import discord
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.colours import clan_embed_colour
from cogs.utils.converters import ClanConverter
from cogs.utils.tasks_helper import (donation_board, embed_update,
                                     super_troops_board)
from cogs.utils.time_danny import human_timedelta
from cogs.utils.verification import clan_verification


class Setup(commands.Cog):
    #  this is a fake cog to send the start and stop commands at once in help.
    def __init__(self, bot):
        self.bot = bot


class StartCommands(commands.Cog, name='Start'):
    """All commands related to start the automations

    **`{prefix}start embed ClanTag`**
    Starts the live updating clan promotional embed in the channel where command was ran

    **`{prefix}start clanlog ClanTag`**
    Starts the clan member logs in the channel where command was ran

    **`{prefix}start cgboard ClanTag`**
    Starts the clan games board in the channel where command was ran

    **`{prefix}start warfeed ClanTag`**
    Starts the clan war feed in the channel where command was ran

    **`{prefix}start donation ClanTag`**
    Starts the clan donation logs in the channel where command was ran

    **`{prefix}start boost ClanTag`**
    Starts the clan super troops board in the channel where command was ran

    **`{prefix}start lastonline ClanTag`**
    Starts the clan estimated last online board in the channel where command was ran

    **`{prefix}start donationboard ClanTag`**
    Starts the clan donation board in the channel where command was ran
    """

    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    async def already_running_error(ctx, check: int, clan: coc.Clan, detail: str) -> None:
        embed = discord.Embed(colour=ctx.red)
        embed.set_author(name=clan.name, icon_url=clan.badge.small)
        if check == 1:
            embed.description = f'{detail} is already running in {ctx.channel.mention} for the clan ' \
                                f'**[{clan.name}]({clan.share_link})**. If you have deleted it by ' \
                                'mistake then first stop it and then start it again. This message will be ' \
                                'automatically deleted after 20 Seconds'
            await ctx.send(embed=embed, delete_after=20.0)
        else:
            embed.description = f'{detail} is already running in {ctx.channel.mention} for the clan ' \
                                f'**[{clan.name}]({clan.share_link})**. This message will be automatically ' \
                                'deleted after 20 Seconds'
            await ctx.send(embed=embed, delete_after=20.0)

    @staticmethod
    async def start_message(ctx, clan, automation_type, update_time):
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.add_field(name='Type', value=automation_type, inline=False)
        embed.add_field(name='Channel', value=ctx.channel.mention, inline=False)
        embed.add_field(name='Update Time', value=update_time, inline=False)
        embed.add_field(name='Enabled?', value='True <:green:770283297422835722>', inline=False)
        if automation_type in ['Clan Embed', 'Clan Last Online Board', 'Clan Trophies Board', 'Clan Donation Board',
                               'Clan Super Troops Board']:
            embed.add_field(name='**Note**',
                            value="*You can delete this confirmation message\nbut please don't delete the **Board "
                                  'Message**.*')
        if automation_type == 'Clan War Feed':
            if clan.public_war_log is False:
                embed.add_field(name='Important Note',
                                value="Clan War Log is Private. **Normal War Updates won't be posted**.\n"
                                      'CWL War Updates will be posted when it will start.',
                                inline=False)

        embed.set_thumbnail(url=clan.badge.small)
        await ctx.send(embed=embed)

    async def last_online_message(self, clan: coc.Clan) -> discord.Embed:
        to_insert = []
        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x (clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT)
                   ON CONFLICT (player_tag) DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag,
                   player_name = excluded.player_name
                """

        async for player in clan.get_detailed_members():
            to_insert.append({'clan_name': player.clan.name,
                              'clan_tag': player.clan.tag,
                              'player_name': player.name,
                              'player_tag': player.tag,
                              })
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_insert)

        colour = await clan_embed_colour(clan.level)
        query = """SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 ORDER BY last_updated
                                       DESC NULLS LAST"""
        fetch_data = await self.bot.db.fetch(query, clan.tag)

        last_online_data = ''
        last_online = [(n['last_updated'], n['player_name']) for n in fetch_data]
        for details in last_online:
            converted_time = f'{human_timedelta(details[0], accuracy=2, brief=True, suffix=False)}' \
                if details[0] is not None else str(None)
            last_online_data += f'{converted_time:<13}{details[1]}\n'
        embed = discord.Embed(description=f'```Last Online  In Game Name\n{last_online_data}```',
                              colour=colour, timestamp=datetime.utcnow())
        embed.set_footer(text='Last updated', icon_url=self.bot.user.avatar_url)
        embed.set_author(name=clan.name, icon_url=clan.badge.url)
        return embed

    @commands.group()
    @commands.cooldown(3, 20, commands.BucketType.user)
    async def start(self, ctx):
        """All commands related to start the automations"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help('Start')

    @start.command()
    @checks.manage_guild()
    async def embed(self, ctx, clan: ClanConverter = None):
        """Starts the live updating clan promotional embed in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per hour`
        <:02:813839266630467604>`Shows all the basic information related to a clan`
        <:03:813839266554970142>`Can change clan requirements anytime`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start embed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT guild_id, message_id, channel_id FROM clan_embed WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 1, clan, 'Clan Promotional Embed')

        query = """INSERT INTO clan_embed (guild_id, channel_id, message_id, clan_tag, requirements, toggle) VALUES
                   ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                   channel_id = excluded.channel_id, message_id = excluded.message_id,clan_tag = excluded.clan_tag,
                   requirements = excluded.requirements, toggle = excluded.toggle
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        def check(user):
            return user.author.id == ctx.author.id and user.channel == ctx.channel

        await ctx.send('Do you want to add any Requirements in your Clan embed message?\n'
                       'Please only reply with `Yes/yes or No/no`. You have 2 minutes!')
        try:
            user_response = await self.bot.wait_for('message', check=check, timeout=120.0)
        except asyncio.TimeoutError:
            return await ctx.send('You took too long to answer! Please run the command again.')

        if user_response.content.lower() == 'yes':
            await ctx.send("What is your clan requirements? Please make sure that your clan requirements shouldn't "
                           'exceed 100 characters. **You have 2 minutes to answer**')
            try:
                requirements = await self.bot.wait_for('message', check=check, timeout=120.0)
            except asyncio.TimeoutError:
                return await ctx.send('You took too long to provide ne your Clan Requirements! Please run the '
                                      'command again.')
            if len(requirements.content) > 100:
                return await ctx.send(f"Your clan requirements total length is exceeding 100. It's "
                                      f'{len(requirements.content)} at the moment.\nPlease run the command again '
                                      f"and make sure that it shouldn't cross **100 length**.")

            embed_message = await embed_update(clan, requirements.content)
            message = await ctx.send(embed=embed_message)
            await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, message.id, clan.tag,
                                 requirements.content, True)
            await self.start_message(ctx, clan, 'Clan Promotional Embed', 'Per 1 Hour')
        elif user_response.content.lower() == 'no':
            embed_message = await embed_update(clan, None)
            message = await ctx.send(embed=embed_message)
            await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, message.id, clan.tag, None, True)
            await self.start_message(ctx, clan, 'Clan Promotional Embed', 'Per 1 Hour')
        else:
            raise commands.BadArgument("I didn't expected this response..! Only reply with `Yes/yes or No/no`. "
                                       'Please run the command again!')

    @start.command()
    @checks.manage_guild()
    async def clanlog(self, ctx, clan: ClanConverter = None):
        """Starts the clan member logs in the channel where command was ran.

        **Key Feature**
        <:01:813839265876148224>`Get basic info of a member when they leave/join`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start clanlog #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_member_log WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 0, clan, 'Clan Member Logs')

        query = """INSERT INTO clan_member_log (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT
                   (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   clan_tag = excluded.clan_tag
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        if clan.tag not in self.bot.clan_member_logs_tags:
            self.bot.clan_member_logs_tags.append(clan.tag)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag)
        await self.start_message(ctx, clan, 'Clan Member Logs', 'Maximum 3 Minutes')

    @start.command()
    @checks.manage_guild()
    async def lastonline(self, ctx, clan: ClanConverter = None):
        """Starts the clan estimated last online board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows all the estimated last online of a member`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start lastonline #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT guild_id, channel_id, message_id FROM clan_last_online_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 1, clan, 'Clan Last Online Board')

        query = """INSERT INTO clan_last_online_board (guild_id, channel_id, clan_tag, message_id)
                   VALUES ($1, $2, $3, $4) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                   channel_id = excluded.channel_id, clan_tag = excluded.clan_tag, message_id = excluded.message_id
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        data = await self.last_online_message(clan)
        message = await ctx.send(embed=data)
        if clan.tag not in self.bot.last_online_tags:
            self.bot.last_online_tags.append(clan.tag)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag, message.id)
        await self.start_message(ctx, clan, 'Clan Last Online Board', 'Per 30 Minutes')

    @start.command(hidden=True)
    @checks.manage_guild()
    async def trophies(self, ctx, clan: ClanConverter = None):
        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_trophies_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 1, clan, 'Clan Trophies Board')

        query = """INSERT INTO clan_trophies_board (guild_id, channel_id, clan_tag, message_id) VALUES ($1, $2, $3, $4)
                   ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   clan_tag = excluded.clan_tag, message_id = excluded.message_id
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        e = ''
        i = 00
        colour = await clan_embed_colour(clan.level)
        async for player in clan.get_detailed_members():
            i += 0o1
            e += f'{i:<2} {player.trophies:<5} {player.attack_wins:<4} {player.defense_wins:<4} {player.name:<2} \n'
        embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```', colour=colour,
                              timestamp=datetime.utcnow())
        embed.set_author(name=f'{clan.name} - {clan.tag}', icon_url=clan.badge.url)
        embed.set_footer(icon_url=self.bot.user.avatar_url, text='Last Updated')
        message = await ctx.send(embed=embed)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag, message.id)
        await self.start_message(ctx, clan, 'Clan Trophies Board', 'Per 30 Minutes')

    @start.command()
    @checks.manage_guild()
    async def donationboard(self, ctx, clan: ClanConverter = None):
        """Starts the clan donation board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per hour`
        <:02:813839266630467604>`Donation/Receive won't reset if a player leave and join clan`
        <:03:813839266554970142>`Get new board per season`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start donationboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_donation_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 1, clan, 'Clan donation board')

        query = """INSERT INTO clan_donation_board (guild_id, channel_id, message_id, clan_tag) VALUES ($1, $2, $3, $4)
                   ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   message_id = excluded.message_id, clan_tag = excluded.clan_tag
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        donation_message = await donation_board(self, clan, 0)
        message = await ctx.send(embed=donation_message)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, message.id, clan.tag)
        await self.start_message(ctx, clan, 'Clan Donation Board', 'Per 1 Hour')
        if clan.tag not in self.bot.donation_board_tags:
            self.bot.donation_board_tags.append(clan.tag)

    @start.command()
    @checks.manage_guild()
    async def cgboard(self, ctx, clan: ClanConverter = None):
        """Starts the clan games board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows the 98% accurate clan games points`
        <:03:813839266554970142>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start cgboard #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_cg_board WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 0, clan, 'Clan Games Board')

        query_clan_games = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, clan_name, clan_tag)
                              SELECT x.player_name, x.player_tag, x.cg_points, x.clan_name, x.clan_tag FROM
                              jsonb_to_recordset($1::jsonb) AS x (player_name TEXT, player_tag TEXT, cg_points BIGINT,
                              clan_name TEXT, clan_tag TEXT) ON CONFLICT (player_tag) DO UPDATE SET cg_point =
                              excluded.cg_point, clan_name = excluded.clan_name, clan_tag = excluded.clan_tag
                            """

        query = """INSERT INTO clan_cg_board (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT (clan_tag)
                   DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id, clan_tag =
                   excluded.clan_tag
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        to_insert = []
        async for player in clan.get_detailed_members():
            to_insert.append({'player_name': player.name,
                              'player_tag': player.tag,
                              'cg_points': player.get_achievement('Games Champion').value,
                              'clan_name': player.clan.name,
                              'clan_tag': player.clan.tag
                              })
            await asyncio.sleep(0.01)
        await ctx.db.execute(query_clan_games, to_insert)
        if clan.tag not in self.bot.clan_games_tags:
            self.bot.clan_games_tags.append(clan.tag)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag)
        await self.start_message(ctx, clan, 'Clan Games Board', 'Per 30 Minutes')

    @start.command()
    @checks.manage_guild()
    async def warfeed(self, ctx, clan: ClanConverter = None):
        """Starts the clan war feed in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 30 minutes`
        <:02:813839266630467604>`Shows the war stats with clans rosters`
        <:03:813839266554970142>`Get missed attacks list when war ends`
        <:04:813839266861416448>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start warfeed #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_war_feed WHERE clan_tag = $1"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 0, clan, 'Clan War Feed')

        query = """INSERT INTO clan_war_feed (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3)
                   ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   clan_tag = excluded.clan_tag
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag)
        await self.start_message(ctx, clan, 'Clan War Feed', 'Per 30 Minutes')

    @start.command()
    @checks.manage_guild()
    async def donation(self, ctx, clan: ClanConverter = None):
        """Starts the clan donation logs in the channel where command was ran.

        **Key Feature**
        <:01:813839265876148224>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start donation #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_donation_logs WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 0, clan, 'Clan Donation Logs')

        query = """INSERT INTO clan_donation_logs (guild_id, channel_id, toggle, type, clan_tag, detailed) VALUES
                   ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = $1,
                   channel_id = excluded.channel_id, toggle = excluded.toggle, type = excluded.type,
                   clan_tag = excluded.clan_tag, detailed = excluded.detailed
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, True, 'donation', clan.tag, 'detailed')
        if clan.tag not in self.bot.clan_donation_tags:
            self.bot.clan_donation_tags.append(clan.tag)
        await self.start_message(ctx, clan, 'Clan Donation Logs', 'Maximum 3 Minutes')

    @start.command()
    @checks.manage_guild()
    async def boost(self, ctx, clan: ClanConverter = None):
        """Starts the clan super troops board in the channel where command was ran.

        **Key Features**
        <:01:813839265876148224>`Updates per 2 hours`
        <:02:813839266630467604>`Shows the active super troops of clan members`
        <:03:813839266554970142>`No maximum limit for a server`

        **Argument**
        <:don:822863655267074068>`Clan Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}start boost #2RUYVJVU `

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if clan is None:
            raise commands.BadArgument('Clan Tag is a required argument which is missing. Run the command with it.')

        query = """SELECT channel_id FROM clan_super_troops_board WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await ctx.db.fetchrow(query, clan.tag)
        if fetch:
            if ctx.channel.id == fetch['channel_id']:
                return await self.already_running_error(ctx, 1, clan, 'Clan Super Troops Board')

        query = """INSERT INTO clan_super_troops_board (guild_id, channel_id, clan_tag, message_id, toggle) VALUES
                   ($1, $2, $3, $4, $5) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                    channel_id = excluded.channel_id, clan_tag = excluded.clan_tag, message_id = excluded.message_id,
                    toggle = TRUE
                """

        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is not True:
            return await ctx.send(embed=clan_check)

        data = await super_troops_board(clan)
        message = await ctx.send(embed=data)
        await ctx.db.execute(query, ctx.guild.id, ctx.channel.id, clan.tag, message.id, True)
        await self.start_message(ctx, clan, 'Clan Super Troops Board', 'Per 2 Hours')


def setup(bot):
    bot.add_cog(StartCommands(bot))
    bot.add_cog(Setup(bot))
