import asyncio
import importlib
import io
import os
import re
import subprocess
import sys
import textwrap
import time
import traceback
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path

import discord
import orjson
from discord.ext import commands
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

        sep = "+".join("-" * w for w in self._widths)
        sep = f"+{sep}+"

        to_draw = [sep]

        def get_entry(d):
            elem = "|".join(f"{e:^{self._widths[i]}}" for i, e in enumerate(d))
            return f"|{elem}|"

        to_draw.append(get_entry(self._columns))
        to_draw.append(sep)

        for row in self._rows:
            to_draw.append(get_entry(row))

        to_draw.append(sep)
        return "\n".join(to_draw)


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

    @commands.command(name="quit")
    @commands.is_owner()
    async def _quit(self, ctx):
        await self.bot.close()

    @commands.command(hidden=True)
    @commands.is_owner()
    async def load(self, ctx, *, module):
        try:
            self.bot.load_extension(module)
            self.bot.slash_commands.get_cog(module)
        except commands.ExtensionError as e:
            await ctx.send(f"{e.__class__.__name__}: {e}")
        else:
            await ctx.send("\N{OK HAND SIGN}")

    @commands.command(hidden=True)
    @commands.is_owner()
    async def unload(self, ctx, *, module):
        try:
            self.bot.unload_extension(module)
            self.bot.slash_commands.remove_cog_slash_command(module)
        except commands.ExtensionError as e:
            await ctx.send(f"{e.__class__.__name__}: {e}")
        else:
            await ctx.send("\N{OK HAND SIGN}")

    @commands.group(name="reload", hidden=True, invoke_without_command=True)
    async def _reload(self, ctx, *, module):
        try:
            self.bot.reload_extension(module)
            self.bot.slash_commands.remove_cog_slash_command(module)
        except commands.ExtensionError as e:
            await ctx.send(f"{e.__class__.__name__}: {e}")
        else:
            self.bot.slash_commands.get_cog(module)
            await ctx.send("\N{OK HAND SIGN}")

    _GIT_PULL_REGEX = re.compile(r"\s*(?P<filename>.+?)\s*\|\s*[0-9]+\s*[+-]+")

    def find_modules_from_git(self, output):
        files = self._GIT_PULL_REGEX.findall(output)
        ret = []
        for file in files:
            root, ext = os.path.splitext(file)
            if ext != ".py":
                continue

            if root.startswith("cogs/"):
                # A submodule is a directory inside the main cog directory for
                # my purposes
                ret.append((root.count("/") - 1, root.replace("/", ".")))

        # For reload order, the submodules should be reloaded first
        ret.sort(reverse=True)
        return ret

    def reload_or_load_extension(self, module):
        try:
            self.bot.reload_extension(module)
        except commands.ExtensionNotLoaded:
            self.bot.load_extension(module)

    @_reload.command(name="all", hidden=True)
    async def _reload_all(self, ctx):
        async with ctx.typing():
            stdout, stderr = await self.run_process("git pull")

        # progress and stuff is redirected to stderr in git pull
        # however, things like "fast forward" and files
        # along with the text "already up-to-date" are in stdout

        if stdout.startswith("Already up to date."):
            return await ctx.send(stdout)

        modules = self.find_modules_from_git(stdout)
        mods_text = "\n".join(f"{index}. `{module}`" for index, (_, module) in enumerate(modules, start=1))
        prompt_text = f"This will update the following modules, are you sure?\n{mods_text}"
        confirm = await ctx.prompt(prompt_text, reacquire=False)
        if not confirm:
            return await ctx.send("Aborting.")

        statuses = []
        for is_submodule, module in modules:
            if is_submodule:
                try:
                    actual_module = sys.modules[module]
                except KeyError:
                    statuses.append((ctx.tick(None), module))
                else:
                    try:
                        importlib.reload(actual_module)
                    except Exception as e:
                        print(e)
                        statuses.append((ctx.tick(False), module))
                    else:
                        statuses.append((ctx.tick(True), module))
            else:
                try:
                    self.reload_or_load_extension(module)
                except commands.ExtensionError:
                    statuses.append((ctx.tick(False), module))
                else:
                    statuses.append((ctx.tick(True), module))

        await ctx.send("\n".join(f"{status}: `{module}`" for status, module in statuses))

    @_reload.command()
    async def utility(self, ctx, utility: str):
        try:
            importlib.reload(sys.modules[utility])
        except Exception as exc:
            error = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
            await ctx.send(error)
        else:
            await ctx.send("\N{OK HAND SIGN}")

    @commands.command(pass_context=True, hidden=True, name="eval")
    @commands.is_owner()
    async def _eval(self, ctx, *, body: str):
        env = {
            "bot": self.bot,
            "ctx": ctx,
            "coc": self.bot.coc,
            "channel": ctx.channel,
            "author": ctx.author,
            "guild": ctx.guild,
            "message": ctx.message,
            "_": self._last_result,
        }

        env.update(globals())

        body = self.cleanup_code(body)
        stdout = io.StringIO()

        to_compile = f"async def func():\n{textwrap.indent(body, '  ')}"

        try:
            exec(to_compile, env)
        except Exception as e:
            return await ctx.send(f"```py\n{e.__class__.__name__}: {e}\n```")

        func = env["func"]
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
            fp = io.BytesIO(fmt.encode("utf-8"))
            return await ctx.send("Too many results...", file=discord.File(fp, "results.txt"))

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
        strategy = ctx.db.fetch
        try:
            start = time.perf_counter()
            results = await strategy(query)
            dt = (time.perf_counter() - start) * 1000.0
        except Exception:
            return f"```py\n{traceback.format_exc()}\n```", None
        else:
            return results, dt

    @commands.command(hidden=True)
    @commands.is_owner()
    async def sql(self, ctx, *, query: str):
        results, timer = await self.execute_sql(ctx, query)
        if not timer:
            return await self.safe_send(ctx, results)

        rows = len(results)
        if rows == 0:
            return await ctx.send(f"`{timer:.2f}ms: {results}`")

        headers = list(results[0].keys())  # type: ignore
        table = TabularData()
        table.set_columns(headers)
        table.add_rows(list(r.values()) for r in results)  # type: ignore
        render = table.render()

        fmt = f"```\n{render}\n```\n*Returned {rows} rows in {timer:.2f}ms*"
        return await self.safe_send(ctx, fmt)

    @commands.is_owner()
    @commands.command()
    async def master_reset(self, ctx):
        await ctx.send("Started")
        start = time.perf_counter()
        now = datetime.utcnow()
        month = datetime.utcnow().strftime("%B")
        cg_board = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        await self.bot.db.execute("""DELETE FROM clan_games_points WHERE player_tag IS NOT NULL""")
        player_tags = []
        async for clan in self.bot.coc.get_clans((n[0] for n in cg_board)):
            player_tags.extend((p.tag for p in clan.members))
        async for player in self.bot.coc.get_players(player_tags):
            await self.bot.db.execute(
                """INSERT INTO clan_games_points (player_name, player_tag, cg_point, month,
            new_points, last_updated, clan_name, clan_tag)VALUES
                         ($1, $2, $3, $4, $5, $6, $7, $8)""",
                player.name,
                player.tag,
                player.get_achievement("Games Champion").value,
                month,
                0,
                now,
                player.clan.name,
                player.clan.tag,
            )
        await ctx.send(f"Clan Games data Master reset done {(time.perf_counter() - start) * 1000}ms")

    @commands.command()
    @commands.is_owner()
    async def reset(self, ctx, clan_tag: str):
        query = "DELETE FROM last_online_data WHERE clan_tag=$1 AND last_updated IS NULL"
        await self.bot.db.execute(query, clan_tag)
        to_fetch = await self.bot.db.fetch("""SELECT player_tag FROM last_online_data WHERE clan_tag=$1""", clan_tag)
        clan = await self.bot.coc.get_clan(clan_tag)
        async for player in clan.get_detailed_members():
            if player.tag not in [n[0] for n in to_fetch]:
                query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)
                           VALUES ($1, $2, $3, $4)"""
                await self.bot.db.execute(query, player.clan.name, player.clan.tag, player.name, player.tag)
        await ctx.send("Success!")

    @commands.command()
    @commands.is_owner()
    async def pm(self, ctx, user_id: int, *, content: str):
        user = self.bot.get_user(user_id) or (await self.bot.fetch_user(user_id))

        fmt = (
            f"{content}\n\n**This is a DM sent from BOT OWNER because i have found a bug in a command which you "
            "ran earlier!**\n**I do not monitor this DM**"
        )

        try:
            await user.send(fmt)
        except:
            await ctx.send(f"Could not PM user by ID {user_id}.")
        else:
            await ctx.send("PM successfully sent.")

    @commands.is_owner()
    @commands.group(invoke_without_command=True)
    async def ban(self, ctx):
        await ctx.send("Please specify ban what?")

    @ban.command()
    async def user(self, ctx, user_id: int, reason: str):
        u = await self.bot.fetch_user(user_id)
        query = """INSERT INTO blacklisted_users (user_id, user_name, reason) VALUES ($1, $2, $3)"""
        await self.bot.db.execute(query, user_id, u.name, reason)
        self.bot.blacklisted.append(user_id)
        await ctx.send(f"Banned {u.name} {u.id} from bot")

    @ban.command()
    async def guild(self, ctx, guild_id: int):
        guild = self.bot.get_guild(guild_id)
        await self.bot.db.execute("""INSERT INTO blacklisted_guilds (guild_id) VALUES ($1)""", guild_id)
        self.bot.blacklisted_guilds.append(guild_id)
        try:
            await guild.leave()
        except AttributeError:
            pass
        await ctx.send(f"Banned Guild id - {guild_id} from bot")

    @commands.is_owner()
    @commands.group()
    async def unban(self, ctx):
        await ctx.send("Please specify unban what?")

    @unban.command("user")
    async def _user(self, ctx, x: int):
        self.bot.blacklisted.remove(x)
        query = "DELETE FROM blacklisted_users WHERE user_id=$1"
        await self.bot.db.execute(query, x)
        await ctx.send("Success")

    @unban.command(name="guild")
    async def _guild(self, ctx, guild_id: int):
        self.bot.blacklisted_guilds.remove(guild_id)
        query = "DELETE FROM blacklisted_guilds WHERE guild_id = $1"
        await self.bot.db.execute(query, guild_id)
        await ctx.send("Success")

    @commands.is_owner()
    @commands.group(invoke_without_command=True)
    async def slashcommands(self, ctx):
        slash_commands = await self.bot.get_slash_commands()
        table = TabularData()
        table.set_columns(["Command ID", "Command Name"])
        table.add_rows([command.get("id"), command.get("name")] for command in slash_commands)
        await ctx.send(f"```\n{table.render()}```")

    @slashcommands.command()
    async def sync(self, ctx):
        command_files = [p.stem for p in Path(".").glob("data/slash_commands/*.json")]
        total_commands = []
        for file in command_files:
            with open(f"data/slash_commands/{file}.json", "r") as command_file:
                total_commands.extend(orjson.loads(command_file.read())["commands"])

        payload = orjson.loads(orjson.dumps(total_commands, option=orjson.OPT_INDENT_2).decode("utf-8"))
        try:
            await self.bot.bulk_upsert_slash_commands(payload)
        except Exception as exc:
            error = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
            await ctx.send(error)
        else:
            await ctx.send(f"Successfully synced {len(payload)} global slash commands.")

    @slashcommands.command()
    async def edit(self, ctx, command_id, command_name, file):
        with open(f"data/slash_commands/{file}.json", "r") as command_file:
            cmd = orjson.loads(command_file.read())["commands"]

        for x in cmd:
            if x["name"] == command_name:
                try:
                    await self.bot.edit_slash_command(command_id, x)
                except Exception as exc:
                    error = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
                    await ctx.send(error)
                else:
                    await ctx.send(f"Successfully synced {x['name']} command")
                    break
        else:
            await ctx.send(f"Can't fine any command with the name {command_name}")


def setup(bot):
    bot.add_cog(Admin(bot))
