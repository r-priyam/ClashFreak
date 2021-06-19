import asyncio
import datetime
import gc
import io
import logging
import os
import re
import textwrap
import typing
from collections import Counter, defaultdict

import asyncpg
import discord
import psutil
from discord.ext import commands, tasks, menus
from tabulate import tabulate

import config
from cogs.admin import TabularData
from cogs.utils import time_danny

log = logging.getLogger(__name__)

# noinspection RegExpRedundantEscape
_INVITE_REGEX = re.compile(r'(?:https?:\/\/)?discord(?:\.gg|\.com|app\.com\/invite)?\/[A-Za-z0-9]+')


class TabulateData(menus.ListPageSource):
    def __init__(self, data, headers, title):
        super().__init__(data, per_page=7)
        self.title = title
        self.headers = headers

    async def format_page(self, menu, entries):
        headers = self.headers
        embed = discord.Embed(title=self.title)
        tab = tabulate(entries, headers, tablefmt="fancy_grid")
        embed.description = f"```{tab}\n```"
        return embed


def censor_invite(obj, *, _regex=_INVITE_REGEX):
    return _regex.sub('[censored-invite]', str(obj))


def hex_value(arg):
    return int(arg, base=16)


def object_at(addr):
    for o in gc.get_objects():
        if id(o) == addr:
            return o
    return None


# noinspection PyProtectedMember,PyBroadException
class Stats(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.process = psutil.Process()
        self._batch_lock = asyncio.Lock(loop=bot.loop)
        self._data_batch = []
        self.bulk_insert_loop.add_exception_type(asyncpg.PostgresConnectionError)
        self.bulk_insert_loop.start()
        self.process = psutil.Process()

    async def cog_check(self, ctx):
        return await self.bot.is_owner(ctx.author)

    async def bulk_insert(self):
        query = """INSERT INTO commands (guild_id, channel_id, author_id, used, prefix, command, failed)
                   SELECT x.guild, x.channel, x.author, x.used, x.prefix, x.command, x.failed
                   FROM jsonb_to_recordset($1::jsonb) AS
                   x(guild BIGINT, channel BIGINT, author BIGINT, used TIMESTAMP, prefix TEXT, command TEXT,
                   failed BOOLEAN)
                """

        if self._data_batch:
            await self.bot.db.execute(query, self._data_batch)
            total = len(self._data_batch)
            if total > 1:
                log.info('Registered %s commands to the database.', total)
            self._data_batch.clear()

    def cog_unload(self):
        self.bulk_insert_loop.stop()

    @discord.utils.cached_property
    def webhook(self):
        wh_id, wh_token = config.command_webhook
        hook = discord.Webhook.partial(id=wh_id, token=wh_token, adapter=discord.AsyncWebhookAdapter(self.bot.session))
        return hook

    @tasks.loop(seconds=60.0)
    async def bulk_insert_loop(self):
        async with self._batch_lock:
            await self.bulk_insert()

    async def register_command(self, ctx):
        if ctx.command is None:
            return

        command = ctx.command.qualified_name
        self.bot.command_stats[command] += 1
        message = ctx.message
        if ctx.guild is None:
            destination = 'Private Message'
            guild_id = None
        else:
            destination = f'#{message.channel} ({message.guild})'
            guild_id = ctx.guild.id

        async with self._batch_lock:
            self._data_batch.append({
                'guild': guild_id,
                'channel': ctx.channel.id,
                'author': ctx.author.id,
                'used': message.created_at.isoformat(),
                'prefix': ctx.prefix,
                'command': command,
                'failed': ctx.command_failed,
            })

        e = discord.Embed(title='Command', colour=discord.Colour.green())
        e.add_field(name='Name', value=ctx.command.qualified_name)
        e.add_field(name='Author', value=f'{ctx.author} (ID: {ctx.author.id})')
        fmt = f'Channel: {ctx.channel} (ID: {ctx.channel.id})'
        if ctx.guild:
            fmt = f'{fmt}\nGuild: {ctx.guild} (ID: {ctx.guild.id})'
        e.add_field(name='Destination', value=destination)
        e.add_field(name='Location', value=fmt, inline=False)
        e.add_field(name='Content', value=textwrap.shorten(ctx.message.content, width=512))

        e.timestamp = datetime.datetime.utcnow()
        if not await self.bot.is_owner(ctx.author):
            if not config.live:
                return
            await self.webhook.send(embed=e)

        # log.info(f'{IST}: {message.author}({message.author.id}) in {destination}: {message.content}')

    @commands.Cog.listener()
    async def on_command_completion(self, ctx):
        await self.register_command(ctx)

    def censor_object(self, obj):
        if not isinstance(obj, str) and obj.id in self.bot.blacklisted_guilds:
            return '[censored]'
        return censor_invite(obj)

    @commands.is_owner()
    @commands.command(name='commandstats')
    async def command_stats(self, ctx, limit=20):
        counter = self.bot.command_stats
        width = len(max(counter, key=len))

        if limit > 0:
            common = counter.most_common(limit)
        else:
            common = counter.most_common()[limit:]

        output = '\n'.join(f'{k:<{width}}: {c}' for k, c in common)
        await ctx.send(f'```\n{output}\n```')

    @staticmethod
    async def show_guild_stats(ctx):
        lookup = (
            '\N{FIRST PLACE MEDAL}',
            '\N{SECOND PLACE MEDAL}',
            '\N{THIRD PLACE MEDAL}',
            '\N{SPORTS MEDAL}',
            '\N{SPORTS MEDAL}'
        )

        embed = discord.Embed(title='Server Command Stats', colour=discord.Colour.blurple())

        # total command uses
        query = "SELECT COUNT(*), MIN(used) FROM commands WHERE guild_id=$1;"
        count = await ctx.db.fetchrow(query, ctx.guild.id)

        embed.description = f'{count[0]} commands used.'
        embed.set_footer(text='Tracking command usage since').timestamp = count[1] or datetime.datetime.utcnow()

        query = """SELECT command,
                          COUNT(*) as "uses"
                   FROM commands
                   WHERE guild_id=$1
                   GROUP BY command
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id)

        value = '\n'.join(f'{lookup[index]}: {command} ({uses} uses)'
                          for (index, (command, uses)) in enumerate(records)) or 'No Commands'

        embed.add_field(name='Top Commands', value=value)

        query = """SELECT command,
                          COUNT(*) as "uses"
                   FROM commands
                   WHERE guild_id=$1
                   AND used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                   GROUP BY command
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id)

        value = '\n'.join(f'{lookup[index]}: {command} ({uses} uses)'
                          for (index, (command, uses)) in enumerate(records)) or 'No Commands.'
        embed.add_field(name='Top Commands Today', value=value)
        embed.add_field(name='\u200b', value='\u200b')

        query = """SELECT author_id,
                          COUNT(*) AS "uses"
                   FROM commands
                   WHERE guild_id=$1
                   GROUP BY author_id
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id)

        value = '\n'.join(f'{lookup[index]}: <@!{author_id}> ({uses} bot uses)'
                          for (index, (author_id, uses)) in enumerate(records)) or 'No bot users.'

        embed.add_field(name='Top Command Users', value=value)

        query = """SELECT author_id,
                          COUNT(*) AS "uses"
                   FROM commands
                   WHERE guild_id=$1
                   AND used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                   GROUP BY author_id
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id)

        value = '\n'.join(f'{lookup[index]}: <@!{author_id}> ({uses} bot uses)'
                          for (index, (author_id, uses)) in enumerate(records)) or 'No command users.'

        embed.add_field(name='Top Command Users Today', value=value)
        await ctx.send(embed=embed)

    @staticmethod
    async def show_member_stats(ctx, member):
        lookup = (
            '\N{FIRST PLACE MEDAL}',
            '\N{SECOND PLACE MEDAL}',
            '\N{THIRD PLACE MEDAL}',
            '\N{SPORTS MEDAL}',
            '\N{SPORTS MEDAL}'
        )

        embed = discord.Embed(title='Command Stats', colour=member.colour)
        embed.set_author(name=str(member), icon_url=member.avatar_url)

        # total command uses
        query = "SELECT COUNT(*), MIN(used) FROM commands WHERE guild_id=$1 AND author_id=$2;"
        count = await ctx.db.fetchrow(query, ctx.guild.id, member.id)

        embed.description = f'{count[0]} commands used.'
        embed.set_footer(text='First command used').timestamp = count[1] or datetime.datetime.utcnow()

        query = """SELECT command,
                          COUNT(*) as "uses"
                   FROM commands
                   WHERE guild_id=$1 AND author_id=$2
                   GROUP BY command
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id, member.id)

        value = '\n'.join(f'{lookup[index]}: {command} ({uses} uses)'
                          for (index, (command, uses)) in enumerate(records)) or 'No Commands'

        embed.add_field(name='Most Used Commands', value=value, inline=False)

        query = """SELECT command,
                          COUNT(*) as "uses"
                   FROM commands
                   WHERE guild_id=$1
                   AND author_id=$2
                   AND used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                   GROUP BY command
                   ORDER BY "uses" DESC
                   LIMIT 5;
                """

        records = await ctx.db.fetch(query, ctx.guild.id, member.id)

        value = '\n'.join(f'{lookup[index]}: {command} ({uses} uses)'
                          for (index, (command, uses)) in enumerate(records)) or 'No Commands'

        embed.add_field(name='Most Used Commands Today', value=value, inline=False)
        await ctx.send(embed=embed)

    def get_bot_uptime(self, *, brief=False):
        return time_danny.human_timedelta(self.bot.start_time, accuracy=None, brief=brief, suffix=False)

    @commands.command(hidden=True)
    @commands.is_owner()
    async def socketstats(self, ctx):
        delta = datetime.datetime.utcnow() - self.bot.start_time
        minutes = delta.total_seconds() / 60
        total = len(self.bot.socket_stats)
        cpm = total / minutes

        tit = (
            f'Socket Stats , {total} socket events observed ({cpm:.2f}/minute)')
        usage = {key: value for key, value in sorted(self.bot.socket_stats.items(),
                                                     key=lambda item: item[1], reverse=True)}
        fl = [[key, val] for key, val in zip(usage.keys(), usage.values())]
        pages = menus.MenuPages(
            source=TabulateData(fl, ['Event', 'Occurrences'], tit),
            clear_reactions_after=True)
        return await pages.start(ctx)

    @commands.group(invoke_without_command=True)
    @commands.cooldown(1, 30.0, type=commands.BucketType.member)
    @commands.is_owner()
    async def stats(self, ctx, ):
        """Tells you command usage stats for the server or a member."""
        async with ctx.typing():
            server_count = len(self.bot.guilds)
            embed = discord.Embed(
                title=f"{self.bot.user.name} Stats",
                colour=ctx.author.colour
            )
            support_guild = self.bot.get_guild(788481959835729920)
            owner = await self.bot.get_or_fetch_member(support_guild, 753235286066200596)
            embed.set_author(name=str(owner), icon_url=owner.avatar_url)
            embed.add_field(name="Bot Version", value=self.bot.version)
            embed.add_field(name="Total Servers", value=f"{server_count}")

            memory_usage = self.process.memory_full_info().uss / 1024 ** 2
            embed.add_field(name='RAM Usage', value=f'{memory_usage:.2f} MB')
            embed.add_field(name="Uptime", value=f"{self.get_bot_uptime()}")
            embed.set_footer(text='Made with discord.py and coc.py', icon_url='http://i.imgur.com/5BFecvA.png')
            embed.set_thumbnail(url=self.bot.user.avatar_url)
            await ctx.send(embed=embed)

    @stats.command(name='global')
    @commands.is_owner()
    async def stats_global(self, ctx):
        """Global all time command statistics."""

        query = "SELECT COUNT(*) FROM commands;"
        total = await ctx.db.fetchrow(query)

        e = discord.Embed(title='Command Stats', colour=discord.Colour.blurple())
        e.description = f'{total[0]} commands used.'

        lookup = (
            '\N{FIRST PLACE MEDAL}',
            '\N{SECOND PLACE MEDAL}',
            '\N{THIRD PLACE MEDAL}',
            '\N{SPORTS MEDAL}',
            '\N{SPORTS MEDAL}'
        )

        query = """SELECT command, COUNT(*) AS "uses"
                       FROM commands
                       GROUP BY command
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = '\n'.join(
            f'{lookup[index]}: {command} ({uses} uses)' for (index, (command, uses)) in enumerate(records))
        e.add_field(name='Top Commands', value=value, inline=False)

        query = """SELECT guild_id, COUNT(*) AS "uses"
                       FROM commands
                       GROUP BY guild_id
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = []
        for (index, (guild_id, uses)) in enumerate(records):
            if guild_id is None:
                guild = 'Private Message'
            else:
                guild = self.censor_object(self.bot.get_guild(guild_id) or f'<Unknown {guild_id}>')

            emoji = lookup[index]
            value.append(f'{emoji}: {guild} ({uses} uses)')

        e.add_field(name='Top Guilds', value='\n'.join(value), inline=False)

        query = """SELECT author_id, COUNT(*) AS "uses"
                       FROM commands
                       GROUP BY author_id
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = []
        for (index, (author_id, uses)) in enumerate(records):
            user = self.censor_object(self.bot.get_user(author_id) or f'<Unknown {author_id}>')
            emoji = lookup[index]
            value.append(f'{emoji}: {user} ({uses} uses)')

        e.add_field(name='Top Users', value='\n'.join(value), inline=False)
        await ctx.send(embed=e)

    @stats.command(name='today')
    @commands.is_owner()
    async def stats_today(self, ctx):
        """Global command statistics for the day."""

        query = """SELECT failed, COUNT(*) FROM commands WHERE used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                   GROUP BY failed;"""
        total = await ctx.db.fetch(query)
        failed = 0
        success = 0
        question = 0
        for state, count in total:
            if state is False:
                success += count
            elif state is True:
                failed += count
            else:
                question += count

        e = discord.Embed(title='Last 24 Hour Command Stats', colour=discord.Colour.blurple())
        e.description = f'{failed + success + question} commands used today. ' \
                        f'({success} succeeded, {failed} failed, {question} unknown)'

        lookup = (
            '\N{FIRST PLACE MEDAL}',
            '\N{SECOND PLACE MEDAL}',
            '\N{THIRD PLACE MEDAL}',
            '\N{SPORTS MEDAL}',
            '\N{SPORTS MEDAL}'
        )

        query = """SELECT command, COUNT(*) AS "uses"
                       FROM commands
                       WHERE used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                       GROUP BY command
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = '\n'.join(
            f'{lookup[index]}: {command} ({uses} uses)' for (index, (command, uses)) in enumerate(records))
        e.add_field(name='Top Commands', value=value, inline=False)

        query = """SELECT guild_id, COUNT(*) AS "uses"
                       FROM commands
                       WHERE used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                       GROUP BY guild_id
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = []
        for (index, (guild_id, uses)) in enumerate(records):
            if guild_id is None:
                guild = 'Private Message'
            else:
                guild = self.censor_object(self.bot.get_guild(guild_id) or f'<Unknown {guild_id}>')
            emoji = lookup[index]
            value.append(f'{emoji}: {guild} ({uses} uses)')

        e.add_field(name='Top Guilds', value='\n'.join(value), inline=False)

        query = """SELECT author_id, COUNT(*) AS "uses"
                       FROM commands
                       WHERE used > (CURRENT_TIMESTAMP - INTERVAL '1 day')
                       GROUP BY author_id
                       ORDER BY "uses" DESC
                       LIMIT 5;
                    """

        records = await ctx.db.fetch(query)
        value = []
        for (index, (author_id, uses)) in enumerate(records):
            user = self.censor_object(self.bot.get_user(author_id) or f'<Unknown {author_id}>')
            emoji = lookup[index]
            value.append(f'{emoji}: {user} ({uses} uses)')

        e.add_field(name='Top Users', value='\n'.join(value), inline=False)
        await ctx.send(embed=e)

    @stats_today.before_invoke
    @stats_global.before_invoke
    async def before_stats_invoke(self, ctx):
        try:
            await ctx.trigger_typing()
        except:
            return

    @staticmethod
    async def tabulate_query(ctx, query, *args):
        records = await ctx.db.fetch(query, *args)

        if len(records) == 0:
            return await ctx.send('No results found.')

        headers = list(records[0].keys())
        table = TabularData()
        table.set_columns(headers)
        table.add_rows(list(r.values()) for r in records)
        render = table.render()

        fmt = f'```\n{render}\n```'
        if len(fmt) > 2000:
            fp = io.BytesIO(fmt.encode('utf-8'))
            await ctx.send('Too many results...', file=discord.File(fp, 'results.txt'))
        else:
            await ctx.send(fmt)

    @commands.group(hidden=True, invoke_without_command=True)
    @commands.is_owner()
    async def command_history(self, ctx):
        """Command history."""
        query = """SELECT
                            CASE failed
                                WHEN TRUE THEN command || ' [!]'
                                ELSE command
                            END AS "command",
                            to_char(used, 'Mon DD HH12:MI:SS AM') AS "invoked",
                            author_id,
                            guild_id
                       FROM commands
                       ORDER BY used DESC
                       LIMIT 15;
                    """
        await self.tabulate_query(ctx, query)

    @command_history.command(name='for')
    @commands.is_owner()
    async def command_history_for(self, ctx, days: typing.Optional[int] = 7, *, command: str):
        """Command history for a command."""

        query = """SELECT *, t.success + t.failed AS "total"
                       FROM (
                           SELECT guild_id,
                                  SUM(CASE WHEN failed THEN 0 ELSE 1 END) AS "success",
                                  SUM(CASE WHEN failed THEN 1 ELSE 0 END) AS "failed"
                           FROM commands
                           WHERE command=$1
                           AND used > (CURRENT_TIMESTAMP - $2::interval)
                           GROUP BY guild_id
                       ) AS t
                       ORDER BY "total" DESC
                       LIMIT 30;
                    """

        await self.tabulate_query(ctx, query, command, datetime.timedelta(days=days))

    @command_history.command(name='guild', aliases=['server'])
    @commands.is_owner()
    async def command_history_guild(self, ctx, guild_id: int):
        """Command history for a guild."""

        query = """SELECT
                            CASE failed
                                WHEN TRUE THEN command || ' [!]'
                                ELSE command
                            END AS "command",
                            channel_id,
                            author_id,
                            used
                       FROM commands
                       WHERE guild_id=$1
                       ORDER BY used DESC
                       LIMIT 15;
                    """
        await self.tabulate_query(ctx, query, guild_id)

    @command_history.command(name='user', aliases=['member'])
    @commands.is_owner()
    async def command_history_user(self, ctx, user_id: int):
        """Command history for a user."""

        query = """SELECT
                            CASE failed
                                WHEN TRUE THEN command || ' [!]'
                                ELSE command
                            END AS "command",
                            guild_id,
                            used
                       FROM commands
                       WHERE author_id=$1
                       ORDER BY used DESC
                       LIMIT 20;
                    """
        await self.tabulate_query(ctx, query, user_id)

    @command_history.command(name='log')
    @commands.is_owner()
    async def command_history_log(self, ctx, days=7):
        """Command history log for the last N days."""

        query = """SELECT command, COUNT(*)
                       FROM commands
                       WHERE used > (CURRENT_TIMESTAMP - $1::interval)
                       GROUP BY command
                       ORDER BY 2 DESC
                    """

        all_commands = {
            c.qualified_name: 0
            for c in self.bot.walk_commands()
        }

        records = await ctx.db.fetch(query, datetime.timedelta(days=days))
        for name, uses in records:
            if name in all_commands:
                all_commands[name] = uses

        as_data = sorted(all_commands.items(), key=lambda t: t[1], reverse=True)
        table = TabularData()
        table.set_columns(['Command', 'Uses'])
        table.add_rows(tup for tup in as_data)
        render = table.render()

        embed = discord.Embed(title='Summary', colour=discord.Colour.green())
        embed.set_footer(text='Since').timestamp = datetime.datetime.utcnow() - datetime.timedelta(days=days)

        top_ten = '\n'.join(f'{command}: {uses}' for command, uses in records[:10])
        bottom_ten = '\n'.join(f'{command}: {uses}' for command, uses in records[-10:])
        embed.add_field(name='Top 10', value=top_ten)
        embed.add_field(name='Bottom 10', value=bottom_ten)

        unused = ', '.join(name for name, uses in as_data if uses == 0)
        if len(unused) > 1024:
            unused = 'Way too many...'

        embed.add_field(name='Unused', value=unused, inline=False)

        await ctx.send(embed=embed, file=discord.File(io.BytesIO(render.encode()), filename='full_results.txt'))

    @command_history.command(name='cog')
    @commands.is_owner()
    async def command_history_cog(self, ctx, days: typing.Optional[int] = 7, *, cog: str = None):
        """Command history for a cog or grouped by a cog."""

        interval = datetime.timedelta(days=days)
        if cog is not None:
            cog = self.bot.get_cog(cog)
            if cog is None:
                return await ctx.send(f'Unknown cog: {cog}')

            query = """SELECT *, t.success + t.failed AS "total"
                           FROM (
                               SELECT command,
                                      SUM(CASE WHEN failed THEN 0 ELSE 1 END) AS "success",
                                      SUM(CASE WHEN failed THEN 1 ELSE 0 END) AS "failed"
                               FROM commands
                               WHERE command = any($1::text[])
                               AND used > (CURRENT_TIMESTAMP - $2::interval)
                               GROUP BY command
                           ) AS t
                           ORDER BY "total" DESC
                           LIMIT 30;
                        """
            return await self.tabulate_query(ctx, query, [c.qualified_name for c in cog.walk_commands()], interval)

        # A more manual query with a manual grouper.
        query = """SELECT *, t.success + t.failed AS "total"
                       FROM (
                           SELECT command,
                                  SUM(CASE WHEN failed THEN 0 ELSE 1 END) AS "success",
                                  SUM(CASE WHEN failed THEN 1 ELSE 0 END) AS "failed"
                           FROM commands
                           WHERE used > (CURRENT_TIMESTAMP - $1::interval)
                           GROUP BY command
                       ) AS t;
                    """

        class Count:
            __slots__ = ('success', 'failed', 'total')

            def __init__(self):
                self.success = 0
                self.failed = 0
                self.total = 0

            def add(self, total_records):
                self.success += total_records['success']
                self.failed += total_records['failed']
                self.total += total_records['total']

        data = defaultdict(Count)
        records = await ctx.db.fetch(query, interval)
        for record in records:
            command = self.bot.get_command(record['command'])
            if command is None or command.cog is None:
                data['No Cog'].add(record)
            else:
                data[command.cog.qualified_name].add(record)

        table = TabularData()
        table.set_columns(['Cog', 'Success', 'Failed', 'Total'])
        data = sorted([
            (cog, e.success, e.failed, e.total)
            for cog, e in data.items()
        ], key=lambda t: t[-1], reverse=True)

        table.add_rows(data)
        render = table.render()
        await ctx.safe_send(f'```\n{render}\n```')

    @commands.command(hidden=True)
    @commands.is_owner()
    async def bothealth(self, ctx):
        healthy = discord.Colour(value=0x43B581)
        unhealthy = discord.Colour(value=0xF04947)
        warning = discord.Colour(value=0xF09E47)
        total_warnings = 0

        embed = discord.Embed(title='Bot Health Report', colour=healthy)

        # Check the connection pool health.
        pool = self.bot.db
        total_waiting = len(pool._queue._getters)
        current_generation = pool._generation

        description = [
            f'Total `Pool.acquire` Waiters: {total_waiting}',
            f'Current Pool Generation: {current_generation}',
            f'Connections In Use: {len(pool._holders) - pool._queue.qsize()}'
        ]

        questionable_connections = 0
        connection_value = []
        for index, holder in enumerate(pool._holders, start=1):
            generation = holder._generation
            in_use = holder._in_use is not None
            is_closed = holder._con is None or holder._con.is_closed()
            display = f'gen={holder._generation} in_use={in_use} closed={is_closed}'
            questionable_connections += any((in_use, generation != current_generation))
            connection_value.append(f'<Holder i={index} {display}>')

        joined_value = '\n'.join(connection_value)
        embed.add_field(name='Connections', value=f'```py\n{joined_value}\n```', inline=False)

        all_tasks = []
        try:
            task_retriever = asyncio.Task.all_tasks
        except AttributeError:
            # future proofing for 3.9 I guess
            task_retriever = asyncio.all_tasks
        else:
            all_tasks = task_retriever(loop=self.bot.loop)
        event_tasks = [
            t for t in all_tasks
            if 'Client._run_event' in repr(t) and not t.done()
        ]

        cogs_directory = os.path.dirname(__file__)
        tasks_directory = os.path.join('discord', 'ext', 'tasks', '__init__.py')
        inner_tasks = [
            t for t in all_tasks
            if cogs_directory in repr(t) or tasks_directory in repr(t)
        ]

        bad_inner_tasks = ", ".join(hex(id(t)) for t in inner_tasks if t.done() and t._exception is not None)
        total_warnings += bool(bad_inner_tasks)
        embed.add_field(name='Inner Tasks', value=f'Total: {len(inner_tasks)}\nFailed: {bad_inner_tasks or "None"}')
        embed.add_field(name='Events Waiting', value=f'Total: {len(event_tasks)}', inline=False)

        command_waiters = len(self._data_batch)
        is_locked = self._batch_lock.locked()
        description.append(f'Commands Waiting: {command_waiters}, Batch Locked: {is_locked}')

        memory_usage = self.process.memory_full_info().uss / 1024 ** 2
        cpu_usage = self.process.cpu_percent() / psutil.cpu_count()
        embed.add_field(name='Process', value=f'{memory_usage:.2f} MiB\n{cpu_usage:.2f}% CPU', inline=False)

        global_rate_limit = not self.bot.http._global_over.is_set()
        description.append(f'Global Rate Limit: {global_rate_limit}')

        if command_waiters >= 8:
            total_warnings += 1
            embed.colour = warning

        if global_rate_limit or total_warnings >= 9:
            embed.colour = unhealthy

        embed.set_footer(text=f'{total_warnings} warning(s)')
        embed.description = '\n'.join(description)
        await ctx.send(embed=embed)

    @commands.command(hidden=True, aliases=['cancel_task'])
    @commands.is_owner()
    async def debug_task(self, ctx, memory_id: hex_value):
        """Debug a task by a memory location."""
        task = object_at(memory_id)
        if task is None or not isinstance(task, asyncio.Task):
            return await ctx.send(f'Could not find Task object at {hex(memory_id)}.')

        if ctx.invoked_with == 'cancel_task':
            task.cancel()
            return await ctx.send(f'Cancelled task object {task!r}.')

        paginator = commands.Paginator(prefix='```py')
        fp = io.StringIO()
        frames = len(task.get_stack())
        paginator.add_line(f'# Total Frames: {frames}')
        task.print_stack(file=fp)

        for line in fp.getvalue().splitlines():
            paginator.add_line(line)

        for page in paginator.pages:
            await ctx.send(page)


def setup(bot):
    if not hasattr(bot, 'command_stats'):
        bot.command_stats = Counter()
    bot.add_cog(Stats(bot))
