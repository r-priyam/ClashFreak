import asyncio
import io
import subprocess
import textwrap
import time
import traceback
from contextlib import redirect_stdout
# noinspection PyProtectedMember
from datetime import datetime

import discord
from discord.ext import commands
# noinspection PyProtectedMember
from discord.utils import _string_width


class TabularData:
    def __init__(self):
        self._widths = []
        self._columns = []
        self._rows = []

    def set_columns(self, columns):
        self._columns = columns
        self._widths = [_string_width(c) + 2 for c in columns]

    def add_row(self, row):
        rows = [str(r) for r in row]
        self._rows.append(rows)
        for index, element in enumerate(rows):
            width = len(element) + 2
            if width > self._widths[index]:
                self._widths[index] = width

    def add_rows(self, rows):
        for row in rows:
            self.add_row(row)

    def clear_rows(self):
        self._rows = []

    def render(self):
        """Renders a table in rST format.
        Example:
        +-------+-----+
        | Name  | Age |
        +-------+-----+
        | Alice | 24  |
        |  Bob  | 19  |
        +-------+-----+
        """

        sep = '+'.join('-' * w for w in self._widths)
        sep = f'+{sep}+'

        to_draw = [sep]

        def get_entry(d):
            elem = '|'.join(f'{e:^{self._widths[i]}}' for i, e in enumerate(d))
            return f'|{elem}|'

        to_draw.append(get_entry(self._columns))
        to_draw.append(sep)

        for row in self._rows:
            to_draw.append(get_entry(row))

        to_draw.append(sep)
        return '\n'.join(to_draw)


class PerformanceMocker:
    """A mock object that can also be used in await expressions."""

    def __init__(self):
        self.loop = asyncio.get_event_loop()

    def __getattr__(self, attr):
        return self

    def __call__(self, *args, **kwargs):
        return self

    def __repr__(self):
        return "<PerformanceMocker>"

    def __await__(self):
        future = self.loop.create_future()
        future.set_result(self)
        return future.__await__()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return self

    def __len__(self):
        return 0

    def __bool__(self):
        return False


class GlobalChannel(commands.Converter):
    async def convert(self, ctx, argument):
        try:
            return await commands.TextChannelConverter().convert(ctx, argument)
        except commands.BadArgument:
            try:
                channel_id = int(argument, base=10)
            except ValueError:
                raise commands.BadArgument(f"Could not find a channel by ID {argument!r}.")
            else:
                channel = ctx.bot.get_channel(channel_id)
                if channel is None:
                    raise commands.BadArgument(f"Could not find a channel by ID {argument!r}.")
                return channel


class Admin(commands.Cog, command_attrs=dict(hidden=True)):
    """Admin-only commands that make the bot dynamic."""

    def __init__(self, bot):
        self.bot = bot
        self._last_result = None
        self.sessions = set()

    async def run_process(self, command):
        try:
            process = await asyncio.create_subprocess_shell(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            result = await process.communicate()
        except NotImplementedError:
            process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            result = await self.bot.loop.run_in_executor(None, process.communicate)

        return [output.decode() for output in result]

    @staticmethod
    def cleanup_code(content):
        """Automatically removes code blocks from the code."""
        # remove ```py\n```
        if content.startswith("```") and content.endswith("```"):
            return "\n".join(content.split("\n")[1:-1])
        return content.strip("` \n")

    async def cog_check(self, ctx):
        return await self.bot.is_owner(ctx.author)

    @staticmethod
    def get_syntax_error(e):
        if e.text is None:
            return f"```py\n{e.__class__.__name__}: {e}\n```"
        return f"```py\n{e.text}{'^':>{e.offset}}\n{e.__class__.__name__}: {e}```"

    @commands.command(hidden=True)
    @commands.is_owner()
    async def restart(self, ctx):
        await ctx.send('Restarting')
        await self.bot.db.close()
        await self.bot.close()

    @commands.command(hidden=True)
    @commands.is_owner()
    async def load(self, ctx, *, module):
        """Loads a module."""
        try:
            self.bot.load_extension(module)
        except commands.ExtensionError as e:
            await ctx.send(f'{e.__class__.__name__}: {e}')
        else:
            await ctx.send('\N{OK HAND SIGN}')

    @commands.command(hidden=True)
    @commands.is_owner()
    async def unload(self, ctx, *, module):
        """Unloads a module."""
        try:
            self.bot.unload_extension(module)
        except commands.ExtensionError as e:
            await ctx.send(f'{e.__class__.__name__}: {e}')
        else:
            await ctx.send('\N{OK HAND SIGN}')

    @commands.group(name='reload', hidden=True, invoke_without_command=True)
    @commands.is_owner()
    async def _reload(self, ctx, *, module):
        """Reloads a module."""
        try:
            self.bot.reload_extension(module)
        except commands.ExtensionError as e:
            await ctx.send(f'{e.__class__.__name__}: {e}')
        else:
            await ctx.send('\N{OK HAND SIGN}')

    @commands.command(pass_context=True, hidden=True, name="eval")
    @commands.is_owner()
    async def _eval(self, ctx, *, body: str):
        env = {
            "bot": self.bot,
            "ctx": ctx,
            'coc': self.bot.coc,
            "channel": ctx.channel,
            "author": ctx.author,
            "guild": ctx.guild,
            "message": ctx.message,
            "_": self._last_result
        }

        env.update(globals())

        body = self.cleanup_code(body)
        stdout = io.StringIO()

        to_compile = f"async def func():\n{textwrap.indent(body, '  ')}"

        try:
            exec(to_compile, env)
        except Exception as e:
            return await ctx.send(f"```py\n{e.__class__.__name__}: {e}\n```")

        func = env['func']
        try:
            with redirect_stdout(stdout):
                ret = await func()
        except Exception:
            value = stdout.getvalue()
            await ctx.send(f"```py\n{value}{traceback.format_exc()}\n```")
        else:
            value = stdout.getvalue()
            try:
                await ctx.message.add_reaction("\u2d7f")
            except:
                pass

            if ret is None:
                if value:
                    await ctx.send(f"```py\n{value}\n```")
            else:
                self._last_result = ret
                await ctx.send(f"```py\n{value}{ret}\n```")

    @staticmethod
    async def safe_send(ctx, fmt):
        if len(fmt) > 8000:
            fp = io.BytesIO(fmt.encode('utf-8'))
            return await ctx.send('Too many results...', file=discord.File(fp, 'results.txt'))

        if len(fmt) < 2000:
            await ctx.send(fmt)
        else:
            coll = ""
            for line in fmt.splitlines(keepends=True):
                if len(coll) + len(line) > 2000:
                    # if collecting is going to be too long, send  what you have so far
                    await ctx.send(coll)
                    coll = ""
                coll += line
            await ctx.send(coll)

    async def execute_sql(self, ctx, query: str):
        query = self.cleanup_code(query)
        is_multistatement = query.count(';') > 1
        if is_multistatement:
            strategy = self.bot.db.fetch
        else:
            strategy = self.bot.db.fetch

        try:
            start = time.perf_counter()
            results = await strategy(query)
            dt = (time.perf_counter() - start) * 1000.0
        except Exception:
            return f'```py\n{traceback.format_exc()}\n```', None
        else:
            return results, dt

    @commands.command(hidden=True)
    @commands.is_owner()
    async def sql(self, ctx, *, query: str):
        """Run some SQL."""
        results, timer = await self.execute_sql(ctx, query)
        if not timer:
            return await self.safe_send(ctx, results)

        rows = len(results)
        if rows == 0:
            return await ctx.send(f'`{timer:.2f}ms: {results}`')

        headers = list(results[0].keys())
        table = TabularData()
        table.set_columns(headers)
        table.add_rows(list(r.values()) for r in results)
        render = table.render()

        fmt = f'```\n{render}\n```\n*Returned {rows} rows in {timer:.2f}ms*'
        return await self.safe_send(ctx, fmt)

    @commands.is_owner()
    @commands.command(name='master_reset')
    async def master_reset(self, ctx):
        await ctx.send('Started')
        start = time.perf_counter()
        now = datetime.utcnow()
        month = datetime.utcnow().strftime("%B")
        cg_board = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        await self.bot.db.execute("""DELETE FROM clan_games_points WHERE player_tag IS NOT NULL""")
        player_tags = []
        async for clan in self.bot.coc.get_clans((n[0] for n in cg_board)):
            player_tags.extend((p.tag for p in clan.members))
        async for player in self.bot.coc.get_players(player_tags):
            await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, 
            new_points, last_updated, clan_name, clan_tag)VALUES
                         ($1, $2, $3, $4, $5, $6, $7, $8)""", player.name, player.tag,
                                      player.get_achievement("Games Champion").value, month, 0, now,
                                      player.clan.name, player.clan.tag)
        await ctx.send(f'Clan Games data Master reset done {(time.perf_counter() - start) * 1000}ms')

    @commands.command()
    @commands.is_owner()
    async def reset(self, ctx, clan_tag: str):
        query = "DELETE FROM last_online_data WHERE clan_tag=$1 AND last_updated IS NULL"
        await self.bot.db.execute(query, clan_tag)
        to_fetch = await self.bot.db.fetch("""SELECT player_tag FROM last_online_data WHERE clan_tag=$1""", clan_tag)
        clan = await self.bot.coc.get_clan(clan_tag)
        async for player in clan.get_detailed_members():
            if player.tag in [n[0] for n in to_fetch]:
                pass
            else:
                await self.bot.db.execute("""INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag) VALUES ($1, $2, $3, $4)""",
                                          player.clan.name, player.clan.tag, player.name, player.tag)
        await ctx.send("Success!")

    @commands.is_owner()
    @commands.group()
    async def ban(self, ctx):
        if ctx.invoked_subcommand is None:
            await ctx.send("Please specify ban what?")

    @ban.command()
    async def user(self, ctx, user_id: int, reason: str):
        u = await self.bot.fetch_user(user_id)
        await self.bot.db.execute("""INSERT INTO blacklisted_users (user_id, user_name, reason) VALUES ($1, $2, $3)""", user_id, u.name, reason )
        self.bot.blacklisted.append(user_id)
        await ctx.send(f'Banned {u.name} {u.id} from bot')

    @ban.command()
    async def guild(self, ctx, guild_id: int):
        guild = self.bot.get_guild(guild_id)
        await self.bot.db.execute("""INSERT INTO blacklisted_guilds (guild_id) VALUES ($1)""", guild_id)
        self.bot.blacklisted_guilds.append(guild_id)
        try:
            await guild.leave()
        except AttributeError:
            pass
        await ctx.send(f'Banned Guild id - {guild_id} from bot')

    @commands.is_owner()
    @commands.command(hidden=True)
    async def table(self, ctx):
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS players (guild_id BIGINT , user_id BIGINT,tag VARCHAR(15) PRIMARY KEY, player_name VARCHAR(18))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS guilds_prefix (guild_id BIGINT PRIMARY KEY,guild_prefix VARCHAR(10))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clans (guild_id BIGINT , user_id BIGINT, tag VARCHAR(15) , clan_name VARCHAR(18))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clanmessage (guild_name VARCHAR(50), guild_id BIGINT, channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20), requirements TEXT)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_member_log (guild_name VARCHAR(50),guild_id BIGINT ,channel_name VARCHAR(50),channel_id BIGINT,clan_name VARCHAR(20),clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_donation_board (guild_name VARCHAR(50), guild_id BIGINT , channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, message_id_2 BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS disabled_channels (guild_id BIGINT , user_id BIGINT, channel_id BIGINT PRIMARY KEY )")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_games_points(player_name varchar(20) , player_tag varchar(16) PRIMARY KEY , cg_point BIGINT, month varchar(12))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_cg_board(guild_name VARCHAR(50), guild_id BIGINT, channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_cg_board(guild_name VARCHAR(50), guild_id BIGINT, channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_games_points(player_name varchar(20) , player_tag varchar(16) PRIMARY KEY , cg_point BIGINT, month varchar(12), new_points BIGINT, last_updated timestamp, clan_name VARCHAR(20), clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_last_online_board(guild_name VARCHAR(50), guild_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20), channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS last_online_data(clan_name VARCHAR(20), clan_tag VARCHAR(20), player_name varchar(20) , player_tag varchar(16) PRIMARY KEY, last_updated timestamp)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_trophies_board(guild_name VARCHAR(50), guild_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20), channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS test(guild_name VARCHAR(50), guild_id BIGINT, channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS blacklisted_users(user_id BIGINT, user_name VARCHAR(50), reason VARCHAR(50))")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_ver_conf(guild_name VARCHAR(50), guild_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20), state BOOLEAN)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS clan_war_feed(guild_name VARCHAR(50), guild_id BIGINT, channel_name VARCHAR(50), channel_id BIGINT, message_id BIGINT, clan_name VARCHAR(20), clan_tag VARCHAR(20), update BOOLEAN, cwl BOOLEAN,"
                                  "message_1 BIGINT, message_2 BIGINT, message_3 BIGINT, message_4 BIGINT, message_5 BIGINT, message_6 BIGINT, message_7 BIGINT)")
        await self.bot.db.execute("CREATE TABLE IF NOT EXISTS blacklisted_guilds(guild_id BIGINT, guild_name VARCHAR(50), reason VARCHAR(50))")
        await ctx.send("ok")


class un_ban(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name='unban')
    @commands.is_owner()
    async def unban(self, ctx):
        await ctx.send("Please specify unban what?")

    @unban.command()
    @commands.is_owner()
    async def user(self, ctx, x: int):
        self.bot.blacklisted.remove(x)
        query = 'DELETE FROM blacklisted_users WHERE user_id=$1'
        await self.bot.db.execute(query, x)
        await ctx.send('Success')

    @unban.command()
    @commands.is_owner()
    async def guild(self, ctx, guild_id: int):
        self.bot.blacklisted_guilds.remove(guild_id)
        query = "DELETE FROM blacklisted_guilds WHERE guild_id = $1"
        await self.bot.db.execute(query, guild_id)
        await ctx.send('Success')

    @commands.command()
    @commands.is_owner()
    async def pm(self, ctx, user_id: int, *, content: str):
        user = self.bot.get_user(user_id) or (await self.bot.fetch_user(user_id))

        fmt = content + '\n\n**This is a DM sent from BOT OWNER because i have found a bug in a command which you ran earlier!**\n' \
                        '**I do not monitor this DM**'
        try:
            await user.send(fmt)
        except:
            await ctx.send(f'Could not PM user by ID {user_id}.')
        else:
            await ctx.send('PM successfully sent.')


def setup(bot):
    bot.add_cog(un_ban(bot))
    bot.add_cog(Admin(bot))
