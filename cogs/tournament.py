import asyncio
import datetime
import logging

import asyncpg
import coc
import discord
from discord.ext import commands

from cogs.utils import time_danny

log = logging.getLogger(__name__)


class Timer:
    __slots__ = ('id', 'name', 'expires', 'channel', 'role')

    def __init__(self, *, record):
        self.id = record['id']
        self.expires = record['end_time']
        self.name = record['event_name']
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
class Experiment(commands.Cog, command_attrs=dict(hidden=True)):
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
        query = """SELECT * FROM tournament WHERE end_time < (CURRENT_DATE + $1::interval) AND active IS TRUE ORDER BY 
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
        query = "UPDATE tournament SET active = False WHERE id = $1"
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

        query = """INSERT INTO tournament (clan_tag, event_name, start_time, end_time, guild_id, channel_id, author_id,
                           requirements, active, reporting_channel, applications, role_id) VALUES ($1, $2, $3, $4, $5, 
                           $6, $7, $8, $9, $10, $11, $12) RETURNING id;
                                """

        row = await connection.fetchrow(query, kwargs.get('clan_tag'), kwargs.get('event_name'),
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

    @commands.command()
    async def test(self, ctx, *, tournament_name):
        important_message = f"Before we start making **{tournament_name}**, Please read some these Quick FAQ's.\n" \
                            f"1. When asked about time you have to provide time in the short format. I mean: For 10 days " \
                            f"you will send **10d** for 10 hours you will send **10h**.\n" \
                            f"2. When asked about channel id's or mention the channel then -\nType `#` in your message box " \
                            f"and it will show you the channels name. Click the one which you want and send.\n" \
                            f"For Channel ID, Click on the channel name and then click on copy ID and send.\n\n" \
                            f"**Please Note: Providing incorrect response will result in restarting the whole process again. " \
                            f"Process will start in 15 seconds.**"
        await ctx.send(important_message)
        await asyncio.sleep(16)
        note = 'You have 2 minutes to answer this question or else it will be timed out, Thank you.'

        await ctx.send(f"Please provide me the Clan Tag for which you would like to start the tournament "
                       f"{tournament_name}.\n{note}")
        clan_tag = await self.wait_helper(ctx)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except (coc.NotFound, coc.InvalidArgument):
            return await ctx.send(
                'No Clan Exist with the provided Clan Tag, Please check your Tag and run command again')

        await ctx.send(f"Please provide the {tournament_name} requirements")
        requirements = await self.wait_helper(ctx)

        await ctx.send(f"Please provide the {tournament_name} stop time.\n\n{note}")
        stop_time = await self.wait_helper(ctx)
        converted_time = await time_danny.UserFriendlyTime().convert(ctx, stop_time)

        await ctx.send(f"What's the maximum number of applications which you would like to take for the "
                       f"{tournament_name}. Answer in numbers. Example: 10, 20, 30..\n\n{note}")
        applications = await self.wait_helper(ctx)
        if not applications.isdigit():
            return await ctx.send('Applications max number should be in Digit, Please run the command again..')

        await ctx.send(f"Please provide me the channel id or tag channel to post the Applicant details\n\n{note}")
        feed = await self.wait_helper(ctx)
        feed_channel = await commands.TextChannelConverter().convert(ctx, feed)

        await ctx.send(
            f"Please provide me the channel id or tag channel where i will receive the applications.\n{note}")
        apply = await self.wait_helper(ctx)
        apply_channel = await commands.TextChannelConverter().convert(ctx, apply)

        await ctx.send(f"Please provide me the Role ID or Name who will manage the Tournament. You can skip this "
                       f"question by typing **Skip or skip**\n{note}")
        role_details = await self.wait_helper(ctx)
        role = await commands.RoleConverter().convert(ctx, role_details)

        end_time = converted_time.dt

        unique_id = await self.create_tournament(clan_tag=clan.tag,
                                                 event_name=tournament_name,
                                                 start_time=datetime.datetime.utcnow(),
                                                 end_time=end_time,
                                                 guild_id=ctx.guild.id,
                                                 channel_id=apply_channel.id,
                                                 author_id=ctx.author.id,
                                                 requirements=requirements,
                                                 active=True,
                                                 reporting_channel=feed_channel.id,
                                                 applications=int(applications),
                                                 role=role.id
                                                 )

        e = discord.Embed(title='Tournament Created', colour=ctx.green, timestamp=datetime.datetime.utcnow())
        e.description = f"Clan Details: {clan.name} ({clan.tag})\nTournament Name: {tournament_name}\n" \
                        f"Requirements: {requirements}\nRegistration End Time: In {time_danny.human_timedelta(end_time)}\n" \
                        f"Apply Channel: {apply_channel.mention}\nApplication Feed: {feed_channel.mention}\n Role Managing: {role.mention}"
        await ctx.send(f'Tournament Unique ID: {unique_id}', embed=e)

    @commands.Cog.listener()
    async def on_tournament_timer_complete(self, timer):
        try:
            channel = self.bot.get_channel(timer.channel) or (await self.bot.fetch_channel(timer.channel))
        except discord.HTTPException:
            return

        try:
            await channel.send(f'Hello <@&{timer.role}>, Tournament: {timer.name} Registration Ended, Thank you :)')
        except discord.HTTPException:
            return


def setup(bot):
    bot.add_cog(Experiment(bot))
