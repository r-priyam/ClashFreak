import asyncio
import datetime
import logging

import asyncpg
import coc
import discord
from discord.ext import commands

from cogs.utils import time_danny
from cogs.utils.emojis import town_hall_thumbnail

log = logging.getLogger(__name__)


class Timer:
    __slots__ = ('id', 'name', 'expires', 'channel', 'role')

    def __init__(self, *, record):
        self.id = record['id']
        self.expires = record['end_time']
        self.name = record['tournament_name']
        self.channel = record['channel_id']
        self.role = record['role_id']

    def __eq__(self, other):
        try:
            return self.id == other.id
        except AttributeError:
            return False

    def __hash__(self):
        return hash(self.id)


class MaybeAcquire:
    def __init__(self, connection, *, db):
        self.connection = connection
        self.pool = db
        self._cleanup = False

    async def __aenter__(self):
        if self.connection is None:
            self._cleanup = True
            self._connection = c = await self.pool.acquire()
            return c
        return self.connection

    async def __aexit__(self, *args):
        if self._cleanup:
            await self.pool.release(self._connection)


# noinspection DuplicatedCode,PyBroadException
class Tournament(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._have_data = asyncio.Event(loop=bot.loop)
        self._current_timer = None
        self._task = bot.loop.create_task(self.dispatch_timers())

    async def wait_helper(self, ctx):
        def check(msg):
            return msg.author == ctx.author and ctx.channel == msg.channel

        try:
            message_wait = await self.bot.wait_for('message', check=check, timeout=120.0)
        except asyncio.TimeoutError:
            return await ctx.send('You took too long, Please run the command again.')
        return message_wait.content

    async def get_active_timer(self, *, connection=None, days=7):
        query = """SELECT * FROM tournaments WHERE end_time < (CURRENT_DATE + $1::interval) AND active IS TRUE ORDER BY 
                end_time LIMIT 1"""
        con = connection or self.bot.pool

        record = await con.fetchrow(query, datetime.timedelta(days=days))
        return Timer(record=record) if record else None

    async def wait_for_active_timers(self, *, connection=None, days=7):
        async with MaybeAcquire(connection=connection, db=self.bot.db) as con:
            timer = await self.get_active_timer(connection=con, days=days)
            if timer is not None:
                self._have_data.set()
                return timer

            self._have_data.clear()
            self._current_timer = None
            await self._have_data.wait()
            return await self.get_active_timer(connection=con, days=days)

    async def call_timer(self, timer):
        query = "UPDATE tournaments SET active = False WHERE id = $1"
        await self.bot.db.execute(query, timer.id)

        self.bot.dispatch('tournament_timer_complete', timer)

    async def dispatch_timers(self):
        try:
            while not self.bot.is_closed():
                timer = self._current_timer = await self.wait_for_active_timers(days=40)
                now = datetime.datetime.utcnow()

                if timer.expires >= now:
                    to_sleep = (timer.expires - now).total_seconds()
                    await asyncio.sleep(to_sleep)

                await self.call_timer(timer)
        except asyncio.CancelledError:
            raise
        except (OSError, discord.ConnectionClosed, asyncpg.PostgresConnectionError):
            self._task.cancel()
            self._task = self.bot.loop.create_task(self.dispatch_timers())

    async def create_tournament(self, **kwargs):
        try:
            connection = kwargs.pop('connection')
        except KeyError:
            connection = self.bot.db

        delta = (kwargs.get('end_time') - datetime.datetime.utcnow()).total_seconds()
        if delta <= 60:  # 21600
            pass

        query = """INSERT INTO tournaments (clan_tag, tournament_name, start_time, end_time, guild_id, channel_id, author_id,
                           requirements, active, reporting_channel, applications, role_id) VALUES ($1, $2, $3, $4, $5, 
                           $6, $7, $8, $9, $10, $11, $12) RETURNING id;
                                """

        row = await connection.fetchrow(query, kwargs.get('clan_tag'), kwargs.get('tournament_name'),
                                        kwargs.get('start_time'),
                                        kwargs.get('end_time'), kwargs.get('guild_id'), kwargs.get('channel_id'),
                                        kwargs.get('author_id'), kwargs.get('requirements'), kwargs.get('active'),
                                        kwargs.get('reporting_channel'), kwargs.get('applications'), kwargs.get('role'))

        if delta <= (86400 * 40):  # 40 days
            self._have_data.set()

        if self._current_timer and kwargs.get('end_time') < self._current_timer.expires:
            self._task.cancel()
            self._task = self.bot.loop.create_task(self.dispatch_timers())

        return row[0]

    @commands.group(invoke_without_command=True)
    async def tournament(self, ctx):
        await ctx.send(...)

    @tournament.command()
    async def create(self, ctx, *, tournament_name):
        embed = discord.Embed(title='Important FAQ\'s',
                              description="**Process will start in next 10 seconds.**\n1. When asked about the End Time "
                                          "you have to provide the time in Short Format. Ex: 1 day = 1d, 10hours = 10h"
                                          "7 days = 7d or 1week.\n2. When asked about a channel type `#` in chat and "
                                          "mention the channel or send the exact name of a channel.\n3. When asked about"
                                          " a role tag the role itself or send the exact name of a role",
                              color=0xff8566)
        await ctx.send(embed=embed)
        await asyncio.sleep(10)

        note = 'You Have 2 Minutes To Answer.'

        embed = discord.Embed(title='Question 1', description='Please send the Clan Tag for which you would like to '
                                                              f'start the Tournament: {tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        clan_tag = await self.wait_helper(ctx)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except (coc.NotFound, coc.InvalidArgument):
            return await ctx.send(ctx.error_helper.error_embed('No Clan Exist with the provided Clan Tag, Please check '
                                                               'your Tag and run command again'))

        embed = discord.Embed(title='Question 2', description=f'Please provide the Requirements for Tournament: '
                                                              f'{tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        requirements = await self.wait_helper(ctx)

        embed = discord.Embed(title='Question 3', description=f'Please provide the registration stop time for '
                                                              f'Tournament: {tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        stop_time = await self.wait_helper(ctx)
        converted_time = await time_danny.UserFriendlyTime().convert(ctx, stop_time)

        embed = discord.Embed(title='Question 4',
                              description=f'What\'s the maximum number of applications for Tournament: {tournament_name}'
                                          f'\n**NOTE: Answer must be an Integer, Ex: 10, 20 etc**\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        applications = await self.wait_helper(ctx)
        if not str(applications).isdigit():
            return await ctx.send('Applications max number should be in Digit, Please run the command again..')

        embed = discord.Embed(title='Question 5',
                              description=f'Please provide the Channel Name or Tag the Channel itself to post the '
                                          f'Applicant details for Tournament: {tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        feed = await self.wait_helper(ctx)
        feed_channel = await commands.TextChannelConverter().convert(ctx, feed)

        embed = discord.Embed(title='Question 6',
                              description=f'Please provide the Channel Name or Tag the Channel itself where i will '
                                          f'accept the Applications for Tournament: {tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        apply = await self.wait_helper(ctx)
        apply_channel = await commands.TextChannelConverter().convert(ctx, apply)

        embed = discord.Embed(title='Question 7',
                              description=f'Please provide the Exact Role Name or Tag Role Itself which will have '
                                          f'**Admin** powers for the Tournament: {tournament_name}\n{note}',
                              color=0xff944d)
        await ctx.send(embed=embed)
        role_details = await self.wait_helper(ctx)
        role = await commands.RoleConverter().convert(ctx, role_details)

        unique_id = await self.create_tournament(clan_tag=clan.tag, tournament_name=tournament_name,
                                                 start_time=datetime.datetime.utcnow(), end_time=converted_time.dt,
                                                 guild_id=ctx.guild.id, channel_id=apply_channel.id,
                                                 author_id=ctx.author.id, requirements=requirements,
                                                 active=True, reporting_channel=feed_channel.id,
                                                 applications=int(applications), role=role.id)

        e = discord.Embed(title='Tournament Created', colour=ctx.green, timestamp=datetime.datetime.utcnow())
        e.description = f"Clan Details: {clan.name} ({clan.tag})\nTournament Name: {tournament_name}\n" \
                        f"Requirements: {requirements}\nRegistration End Time: In {time_danny.human_timedelta(converted_time.dt)}\n" \
                        f"Apply Channel: {apply_channel.mention}\nApplication Feed: {feed_channel.mention}\n Role Managing: {role.mention}"
        await ctx.send(f'Tournament Unique ID: {unique_id}', embed=e)

    @staticmethod
    def verification_embed():
        e = discord.Embed(title="Account Verification",
                          description="Please send me your COC account API token.\n"
                                      "To get your account API token follow the steps mentioned below:\n"
                                      "1. Open the Account which you are trying to link with the bot.\n"
                                      "2. **Go to Account settings and click on More Settings**\n"
                                      "3. Scroll to the **Bottom** of More Settings and click on **Show** to get API Token.\n"
                                      "4. Click on **Copy** and paste it here in this channel.\n"
                                      "**You have 2 minutes to complete this!**", colour=0x95a5a6)
        e.set_image(
            url="https://cdn.discordapp.com/attachments/761283707398258728/806937632365871134/imgonline-com-ua-twotoone-mlk95OBKpw3NOtIn.jpg")
        return e

    async def register_player(self, ctx, tournament, player):
        query = """INSERT INTO tournament_registrations (tournament_id, player_tag, registration_time, user_id) 
                   VALUES ($1, $2, $3, $4)
                """
        await ctx.db.execute(query, tournament['id'], player.tag, datetime.datetime.utcnow(), ctx.author.id)
        embed = discord.Embed(title='Success',
                              description=f'Enrolled For Tournament Name: {tournament["tournament_name"]}\nPlayer Name:'
                                          f' {player.name}\nPlayer Tag: {player.tag}\nDiscord User ID: {ctx.author.id}',
                              color=ctx.green)
        await ctx.send(embed=embed)
        self.bot.dispatch('registered_player', ctx, tournament, player)

    @tournament.command()
    async def register(self, ctx, tournament_id: int = None, player_tag=None):
        if not tournament_id and player_tag:
            return await ctx.send(f'**Please provide both the arguments with command. Correct way is - '
                                  f'{ctx.prefix}tournament register TournamentID PlayerTag**')

        player_tag = coc.utils.correct_tag(player_tag)
        if not coc.utils.is_valid_tag(player_tag):
            return await ctx.send('Seems that Player Tag is not correct, Cross check your tag')
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            return await ctx.send("Can't find any Player with the provided tag, Cross check your tag")

        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, tournament_id, ctx.guild.id)
        if not fetch:
            return await ctx.send(embed=ctx.error_helper.error_embed(f'No Tournament with the ID: {tournament_id} is '
                                                                     f'initiated in this server'))

        if ctx.guild.id == fetch['guild_id'] and ctx.channel.id == fetch['channel_id']:
            query_applications = """SELECT count(*) as total FROM tournament_registrations WHERE tournament_id = $1"""
            fetch_applications = await ctx.db.fetchrow(query_applications, tournament_id)
            if fetch_applications['total'] == fetch['applications']:
                return await ctx.send(embed=ctx.error_helper.error_embed('Maximum number of player has already '
                                                                         'registered for this tournament.'))

            query_duplicate = """SELECT player_tag FROM tournament_registrations WHERE player_tag = $1 AND 
                                 tournament_id = $2"""
            fetch_duplicate = await ctx.db.fetchrow(query_duplicate, player.tag, tournament_id)
            if not fetch_duplicate:
                def check(event):
                    return event.author.id == ctx.author.id and event.channel == ctx.channel

                query_player = """SELECT tag FROM players WHERE user_id = $1"""
                fetch_player = await ctx.db.fetch(query_player, ctx.author.id)
                if not fetch_player:
                    await ctx.send(embed=self.verification_embed())
                    try:
                        api_token = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        return await ctx.send("Time ran out, please run the command again!")
                    verify = await ctx.coc.verify_player_token(player.tag, api_token.content.strip())
                    if verify:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=ctx.error_helper.error_embed('Verification Failed, Please provide the correct '
                                                                      'API Token.'))
                else:
                    if player.tag in [n[0] for n in fetch_player]:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=self.verification_embed())
                    try:
                        api_token = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        return await ctx.send("Time ran out, please run the command again!")
                    verify = await ctx.coc.verify_player_token(player.tag, api_token.content.strip())
                    if verify:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=ctx.error_helper.error_embed('Verification Failed, Please provide the correct '
                                                                      'API Token.'))
            await ctx.send(embed=ctx.error_helper.error_embed(f'Provided player tag is already Enrolled for the '
                                                              f'{fetch["tournament_name"]}'))
        elif ctx.guild.id == fetch['guild_id'] and ctx.channel.id != fetch['channel_id']:
            await ctx.send(f"You are running this command in wrong channel. Registration can only be done in "
                           f"<#{fetch['channel_id']}>")

    @commands.Cog.listener()
    async def on_registered_player(self, ctx, tournament, player):
        try:
            channel = tournament['reporting_channel']
            channel = self.bot.get_channel(channel) or (await self.bot.fetch_channel(channel))
        except discord.HTTPException:
            return
        try:
            embed = discord.Embed(color=0x4c9a48, timestamp=datetime.datetime.utcnow())
            embed.title = f'{player.name}({player.tag})'
            embed.description = 'Player Registration'
            embed.add_field(name='Tournament Details',
                            value=f"Tournament Name: {tournament['tournament_name']}\n"
                                  f"Unique ID: {tournament['id']}\n"
                                  f"Registration Ends In: {time_danny.human_timedelta(tournament['end_time'])}",
                            inline=False)
            embed.add_field(name='Player Discord Information',
                            value=f"Discord Name: {ctx.author.name}\nDiscord User ID: {ctx.author.id}",
                            inline=False)
            embed.set_thumbnail(url=town_hall_thumbnail[player.town_hall])
            await channel.send(embed=embed)
        except discord.HTTPException:
            return

    @commands.Cog.listener()
    async def on_tournament_timer_complete(self, timer):
        try:
            channel = self.bot.get_channel(timer.channel) or (await self.bot.fetch_channel(timer.channel))
        except discord.HTTPException:
            return
        try:
            embed = discord.Embed(title='Registration Time Ended',
                                  description=f'Registration for {timer.name} has Ended. No Application will be '
                                              f'Accepted Now.',
                                  color=0x33ccff)
            await channel.send(f'Hello <@&{timer.role}>', embed=embed)
        except discord.HTTPException:
            return


def setup(bot):
    bot.add_cog(Tournament(bot))
