from __future__ import annotations

import asyncio
import datetime
import logging

import asyncpg
import discord
from discord.ext import commands

from cogs.utils import checks, emojis, player_data, time_danny
from cogs.utils.converters import ClanConverter, PlayerConverter, TournamentConverter
from cogs.utils.helper_classes import Verification
from cogs.utils.paginator import Pages, SimplePageSource
from core import ClashFreak

log = logging.getLogger(__name__)


class Timer:
    __slots__ = ("id", "name", "expires", "channel", "role")

    def __init__(self, *, record):
        self.id = record["id"]
        self.expires = record["end_time"]
        self.name = record["tournament_name"]
        self.channel = record["channel_id"]
        self.role = record["role_id"]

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


TOURNAMENT_HELP = """
**Quick points regarding tournaments:**

• When asked about time you have to provide the time in shorter format. Like for Example:
For 10 days you will send 10d, For 1 week you will send 1w.
• When asked about the channel you have to type `#` in your chat box and then select the respective channel and send or
just send the EXACT name of the channel.
• When asked about role then tag the role itself or send the EXACT role name.

**FAQ's:**
1. Does bot will stop taking applications after stop time?
- Correct, It will not accept any application as soon as end time is reached and it will also notify the Managing role
about it.
2. Why does bot asks for Player API token while registering for the tournament?
- Because it ensures that you are the owner of the account and not impersonating anyone.
3. Why does it asks for a role to manage the tournament?
- It's so because that specific role will have all the ADMIN perms for the tournament. Like:
• They can register for someone else when they are not able to.
• THey can remove someone from the registration if they want to and etc..
4. What is the maximum number of Tournament i can start at a time?
- You can start maximum 2 tournaments at a time.

Do you have cool ideas that can be implemented in tournaments? Feel free to contact me at
[Support Server](https://discord.gg/VmK3hQmysq)
"""


# noinspection DuplicatedCode,PyBroadException
class Tournament(commands.Cog):
    """Commands related to Events/Tournament management.

    **`{prefix}tournament create Name`**
    Starts the process of creating a new tournament

    **`{prefix}tournament register ID PlayerTag`**
    Registers a player for the tournament for the give ID

    **`{prefix}tournament deregister ID PlayerTag`**
    De-Registers a player from the tournament

    **`{prefix}tournament applications ID`**
    Get the applications for the tournament in pagination format

    **`{prefix}tournament cancel ID`**
    Cancels the tournament

    **`{prefix}tournament active`**
    Get the details of the active tournaments in the server

    **`{prefix}tournament stats`**
    Get the statistic of all the tournaments in the server

    **`{prefix}tournament info ID`**
    Get information about the tournament

    **`{prefix}tournamentedit townhall`**
    Edits the minimum required townhall level for the tournament

    **`{prefix}tournamentedit endtime`**
    Edits the end time of the tournament

    **`{prefix}tournamentedit feedchannel`**
    Edits the feed channel for the tournament

    **`{prefix}tournamentedit registrationchannel`**
    Edits the registration channel for the tournament

    **`{prefix}tournamentedit application`**
    Edits the maximum number of applications for the tournament

    **`{prefix}tournamentedit role`**
    Edits the managing role for the tournament

    **`{prefix}tournamentedit requirements`**
    Edits the requirements of the tournament
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot
        self._have_data = asyncio.Event(loop=asyncio.get_running_loop())
        self._current_timer = None
        self._task = asyncio.create_task(self.dispatch_timers())

    def cog_unload(self):
        self._task.cancel()

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="\N{FIRST PLACE MEDAL}")

    async def get_active_timer(self, *, connection=None, days=7):
        query = """SELECT * FROM tournaments WHERE end_time < (CURRENT_DATE + $1::interval) AND active IS TRUE ORDER BY
                end_time LIMIT 1"""
        con = connection or self.bot.db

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

        self.bot.dispatch("tournament_timer_complete", timer)

    async def dispatch_timers(self):
        try:
            while not self.bot.is_closed():
                timer = self._current_timer = await self.wait_for_active_timers(days=40)
                now = datetime.datetime.utcnow()

                if timer and timer.expires >= now:
                    to_sleep = (timer.expires - now).total_seconds()
                    await asyncio.sleep(to_sleep)

                await self.call_timer(timer)
        except asyncio.CancelledError:
            raise
        except (OSError, discord.ConnectionClosed, asyncpg.PostgresConnectionError):
            self._task.cancel()
            await self.bot.wait_until_ready()
            self._task = self.bot.loop.create_task(self.dispatch_timers())

    async def create_tournament(self, *args, **kwargs):
        try:
            connection = kwargs.pop("connection")
        except KeyError:
            connection = self.bot.db
        end = kwargs["end_time"]
        delta = end.astimezone(datetime.timezone.utc).replace(tzinfo=None) - datetime.datetime.utcnow()

        query = """INSERT INTO tournaments (clan_tag, tournament_name, start_time, guild_id, channel_id, author_id,
                   requirements, active, reporting_channel, applications, role_id, minimum_town_hall, end_time) VALUES
                   ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13) RETURNING id;
                """

        row = await connection.fetchrow(
            query, *args, kwargs["end_time"].astimezone(datetime.timezone.utc).replace(tzinfo=None)
        )  # noqa

        if delta.total_seconds() <= (86400 * 40):  # 40 days
            self._have_data.set()

        if (
            self._current_timer
            and kwargs.pop("end_time").astimezone(datetime.timezone.utc).replace(tzinfo=None)
            < self._current_timer.expires
        ):  # noqa
            self._task.cancel()
            await self.bot.wait_until_ready()
            self._task = self.bot.loop.create_task(self.dispatch_timers())

        return row[0]

    @commands.group()
    async def tournament(self, ctx):
        """All commands related to the Tournament and it's information"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("tournament")

    async def wait_helper(self, ctx):
        def check(msg):
            return msg.author == ctx.author and ctx.channel == msg.channel

        try:
            message_wait = await self.bot.wait_for("message", check=check, timeout=120.0)
        except asyncio.TimeoutError:
            await ctx.send("You took too long, Please run the command again.")
            return
        return message_wait.content

    @staticmethod
    async def embed_builder(ctx, title, question):
        embed = discord.Embed(color=0x5DADE2)
        embed.title = str(title)
        embed.description = str(question)
        embed.set_footer(text="You Have 2 Minutes To Answer")
        await ctx.send(embed=embed)

    @tournament.command()
    @checks.manage_guild()
    @checks.text_channel_only()
    @commands.cooldown(3, 120, commands.BucketType.user)
    async def create(self, ctx, *, tournament_name=None):
        """Starts the process of creating a new Tournament.
        **It will ask 8 questions regarding the tournament. Answer them carefully with patience.

        **Arguments**
        <:don:822863655267074068>`Tournament Name` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament create Tournament Name`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        if tournament_name is None:
            raise commands.BadArgument(
                f"Tournament name is the required argument which is missing. See `{ctx.prefix}"
                "help tournament create` for the help."
            )

        query = """SELECT count(*) FROM tournaments WHERE guild_id = $1 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, ctx.guild.id)
        if fetch["count"] == 4:
            raise commands.BadArgument(
                "Only 4 Active tournaments is allowed per server. If you want to start extra "
                "please disable any one of them."
            )

        faq = """Process will start in the next 10 seconds.
                • When asked about the **End Time** you have to provide the time in short format.
                **Example:** 1 day = 1d, 10 hours = 10, 7 days = 7d or 1 week.
                • When asked about the channel just type `#` in the chat and then `mention the channel` or you can also
                send the `exact name` of the channel.
                • When asked about a role just type the `exact role name` or `mention` the role itself.

                Got any question? Confused? Feel free to contact us at [Support Server](https://discord.gg/VmK3hQmysq)
              """
        embed = discord.Embed(title="Important FAQ's", description=faq, color=0xFF8566)
        await ctx.send(embed=embed)
        await asyncio.sleep(10)

        title = "Question 1"
        question = "Please send the Clan Tag for which you would like to start the tournament"
        await self.embed_builder(ctx, title, question)
        clan_tag = await self.wait_helper(ctx)
        if clan_tag is None:
            return
        clan = await ClanConverter().convert(ctx, clan_tag)
        verify = await Verification.verify(ctx, clan)
        if not await verify.verification_check():
            return

        title = "Question 2"
        question = "Please provide the requirements for the tournament!"
        await self.embed_builder(ctx, title, question)
        requirements = await self.wait_helper(ctx)
        if requirements is None:
            return

        title = "Question 3"
        question = "When does Tournament registration will stop? **Should be Greater than 30 minutes**"
        await self.embed_builder(ctx, title, question)
        stop_time = await self.wait_helper(ctx)
        if stop_time is None:
            return
        converted_time = await time_danny.UserFriendlyTime().convert(ctx, stop_time)
        delta = converted_time.dt.astimezone(datetime.timezone.utc).replace(tzinfo=None) - datetime.datetime.utcnow()
        if delta.total_seconds() <= 1750:
            raise commands.BadArgument("End time must be greater than 30 minutes")

        title = "Question 4"
        question = (
            "What's the maximum number of applications for the Tournament? **NOTE: Answer must be a digit. "
            "Ex: 10, 20 etc**\n"
        )
        await self.embed_builder(ctx, title, question)
        applications = await self.wait_helper(ctx)
        if applications is None:
            return

        if not str(applications).isdigit():
            raise commands.BadArgument("Applications max number should be in digit, Please run the command again..")

        title = "Question 5"
        question = (
            "Please provide the exact channel name or tag the channel itself to post the details when someone "
            "will register for the tournament."
        )
        await self.embed_builder(ctx, title, question)
        feed = await self.wait_helper(ctx)
        if feed is None:
            return
        feed_channel = await commands.TextChannelConverter().convert(ctx, feed)

        title = "Question 6"
        question = (
            "Please provide the exact channel name or tag the Channel itself where i will accept the "
            "applications for the tournament."
        )
        await self.embed_builder(ctx, title, question)
        apply = await self.wait_helper(ctx)
        if apply is None:
            return
        apply_channel = await commands.TextChannelConverter().convert(ctx, apply)

        title = "Question 7"
        question = (
            "Please provide the exact role name or tag role itself which will have the **Admin** powers for "
            "the tournament"
        )
        await self.embed_builder(ctx, title, question)
        role_details = await self.wait_helper(ctx)
        if role_details is None:
            return
        role = await commands.RoleConverter().convert(ctx, role_details)

        title = "Question 8 (Optional)"
        question = (
            "What is the minimum TownHall level to accept the applications? Ex: 12\nIf you don't want to "
            "keep any minimum TownHall then just answer `pass`."
        )
        await self.embed_builder(ctx, title, question)
        min_town_hall = await self.wait_helper(ctx)

        if not min_town_hall.isdigit():
            if str(min_town_hall.lower()) != "pass":
                raise commands.BadArgument("Expected `pass` or TownHall Level as answer.")
            min_town_hall = 3

        if int(min_town_hall) not in range(3, 15):
            raise commands.BadArgument("Townhall level must be a number and should be in between of 3-14")

        unique_id = await self.create_tournament(
            clan.tag,
            tournament_name,
            datetime.datetime.utcnow(),
            ctx.guild.id,
            apply_channel.id,
            ctx.author.id,
            requirements,
            True,
            feed_channel.id,
            int(applications),
            role.id,
            int(min_town_hall),
            end_time=converted_time.dt,
        )

        e = discord.Embed(title="Tournament Created", colour=ctx.green, timestamp=discord.utils.utcnow())
        e.description = (
            f"Clan Details: {clan.name} ({clan.tag})\nTournament Name: {tournament_name}\n"
            f"Requirements: {requirements}\nRegistration End Time: In "
            f"{time_danny.format_relative(converted_time.dt)}\nApply Channel: {apply_channel.mention}\n"
            f"Application Feed: {feed_channel.mention}\n Role Managing: {role.mention}\n"
            f"Minimum Town Hall required: {min_town_hall}"
        )
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon.url)
        await ctx.send(f"**Tournament Unique ID: {unique_id}**", embed=e)

    async def register_player(self, ctx, tournament, player):
        query = """INSERT INTO tournament_registrations (tournament_id, player_tag, registration_time, user_id)
                   VALUES ($1, $2, $3, $4)
                """
        await ctx.db.execute(query, tournament["id"], player.tag, datetime.datetime.utcnow(), ctx.author.id)
        embed = discord.Embed(
            title="Success",
            description=f'Enrolled For Tournament Name: {tournament["tournament_name"]}\nPlayer Name:'
            f" {player.name}\nPlayer Tag: {player.tag}\nDiscord User ID: {ctx.author.id}",
            color=ctx.green,
        )
        await ctx.send(embed=embed)
        self.bot.dispatch("registered_player", ctx, tournament, player)

    @tournament.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def register(self, ctx, *args):
        """Registers a player for the tournament for the give ID.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Player Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament register 10 #2RUYVJVU`
        It will register the player with the tag `#2RUYVJVU` for the `tournament id: 10`.

        **Required Permissions**
        <:rec:783289641515089951>Player account must be linked to the user profile.
        If not linked then must have a Tournament Managing role to register that player.
        """
        if len(args) < 2 or len(args) > 2:
            raise commands.BadArgument(
                f"Doesn't looks like a valid argument. Check {ctx.prefix}`help tournament "
                "register` to see how to use this command."
            )

        if not args[0].isdigit():
            raise commands.BadArgument("Tournament ID must be a digit.")

        player = await PlayerConverter().convert(ctx, args[1])
        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, int(args[0]), ctx.guild.id)
        if not fetch:
            raise commands.BadArgument(f"I can't find any tournament with the ID: {args[0]} in this server.")

        if player.town_hall < fetch["minimum_town_hall"]:
            raise commands.BadArgument(
                f"Your Town Hall level is low to register for the tournament. You must have "
                f'minimum of {fetch["minimum_town_hall"]} to register.'
            )

        if ctx.channel.id != fetch["channel_id"]:
            raise commands.BadArgument(
                "You are running this command in wrong channel. Registration can only be done "
                f'in <#{fetch["channel_id"]}>'
            )
        query_applications = """SELECT count(*) as total FROM tournament_registrations WHERE tournament_id = $1"""
        fetch_applications = await ctx.db.fetchrow(query_applications, int(args[0]))
        if fetch_applications["total"] == fetch["applications"]:
            raise commands.BadArgument("Maximum number of player has already registered for this tournament.")

        query_duplicate = """SELECT player_tag FROM tournament_registrations WHERE player_tag = $1 AND
                                tournament_id = $2"""
        fetch_duplicate = await ctx.db.fetchrow(query_duplicate, player.tag, int(args[0]))
        if fetch_duplicate:
            raise commands.BadArgument(
                f"Player {player.name} ({player.tag}) is already registered for the " f'{fetch["tournament_name"]}'
            )

        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)

        role_check = discord.utils.get(ctx.author.roles, id=fetch["role_id"])
        if role_check is not None:
            await self.register_player(ctx, fetch, player)
            return
        query_player = """SELECT tag FROM players WHERE user_id = $1 and tag = $2"""
        fetch_player = await ctx.db.fetch(query_player, ctx.author.id, player.tag)
        if not fetch_player:
            raise commands.BadArgument(
                f"{player.name} ({player.tag}) is not linked with the bot for your discord "
                "account. Please link first and then try registering again. Check "
                f"`{ctx.prefix}help add base` for the help."
            )
        await self.register_player(ctx, fetch, player)

    @tournament.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def deregister(self, ctx, *args):
        """De-Registers a player from the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Player Tag` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament deregister 10 #2RUYVJVU`
        It will deregister the player with the tag `#2RUYVJVU` for the `tournament id: 10`.

        **Required Permissions**
        <:rec:783289641515089951>Can only be run by that user who has registered for the account.
        If not then must have a Tournament Managing role to register that player.
        """

        if len(args) < 2 or len(args) > 2:
            raise commands.BadArgument(
                f"Doesn't looks like a valid argument. Check {ctx.prefix}`help tournament "
                "register` to see how to use this command."
            )

        if not args[0].isdigit():
            raise commands.BadArgument("Tournament ID must be a digit.")

        player = await PlayerConverter().convert(ctx, args[1])

        query = """SELECT tournament_registrations.*, tournaments.active, tournaments.guild_id, tournaments.id,
                   tournaments.tournament_name, tournaments.end_time, tournaments.reporting_channel, tournaments.role_id
                   FROM tournament_registrations LEFT JOIN tournaments ON tournament_registrations.tournament_id =
                   tournaments.id WHERE tournament_registrations.tournament_id = $1 AND
                   tournament_registrations.player_tag = $2 AND guild_id = $3 AND active IS TRUE;
                """
        fetch = await ctx.db.fetchrow(query, int(args[0]), player.tag, ctx.guild.id)
        if not fetch:
            raise commands.BadArgument(f"{player.tag} is currently not registered for the Tournament ID: {args[0]}")

        if ctx.author.id == fetch["user_id"]:
            query = """DELETE FROM tournament_registrations WHERE player_tag = $1"""
            await ctx.db.execute(query, player.tag)
            embed = discord.Embed(
                title="Success",
                description=f'Removed Player From Tournament Name: {fetch["tournament_name"]}\n'
                f"Player Name: {player.name}\nPlayer Tag: {player.tag}\nDiscord User "
                f"ID: {ctx.author.id}",
                color=ctx.green,
            )

            await ctx.send(embed=embed)
            self.bot.dispatch("unregistered_player", ctx, fetch, player)
            return
        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)

        role_check = discord.utils.get(ctx.author.roles, id=fetch["role_id"])
        if role_check is None:
            raise commands.BadArgument(
                f"The one who registered can only deregister or only members having" f" <@&{fetch['role_id']}> can!"
            )

        query = """DELETE FROM tournament_registrations WHERE player_tag = $1"""
        await ctx.db.execute(query, player.tag)
        embed = discord.Embed(
            title="Success",
            description=f'Removed Player From Tournament Name: {fetch["tournament_name"]}\n'
            f"Player Name: {player.name}\nPlayer Tag: {player.tag}\nDiscord User "
            f"ID: {ctx.author.id}",
            color=ctx.green,
        )
        await ctx.send(embed=embed)
        self.bot.dispatch("unregistered_player", ctx, fetch, player)
        return

    @staticmethod
    async def player_details(player, discord_details, registered_at):
        league_best = player_data.league_emoji(player.best_trophies)
        clan_details = f"[{player.clan}]({player.clan.share_link})" if player.clan else "Not In Clan"
        embed = discord.Embed()
        embed.description = (
            f"**[{player.name} - {player.tag}]({player.share_link})**\n"
            f"<:xp:771745710739423242>**`{player.exp_level}`** {emojis.league[player.league.name]}**"
            f"`{player.trophies}`** :star:**`{player.war_stars}`**\n\n**Clan**\n**{clan_details}**\n"
            f"**Position**\n{emojis.position[str(player.role)]}`{str(player.role)}`\n"
            f"**Best Trophies**\n{league_best} `{player.best_trophies}`\n**Received/Donated**\n"
            f"`[{player.received}/{player.donations}]`\n**Attack Wins / Defense Wins**\n`"
            f"[{player.attack_wins}/{player.defense_wins}]`"
        )
        embed.add_field(
            name="Registration Details",
            value=f"Discord Details: <@{discord_details}>(ID: {discord_details})\n"
            f"Registration Time: {time_danny.format_relative(registered_at)}",
        )
        embed.set_thumbnail(url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        return embed

    @tournament.command()
    async def applications(self, ctx, tournament_id=None):
        """Get the applications for the tournament in pagination format.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament applications 10`

        **Required Permissions**
        <:rec:783289641515089951>Must have a Tournament Managing Role.
        """

        if not tournament_id:
            raise commands.BadArgument("Please provide the tournament id with the command which you want to cancel.")

        if not tournament_id.isdigit():
            raise commands.BadArgument("Tournament ID must be a digit.")

        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)

        query = """SELECT tournaments.*, COUNT(tournament_registrations.tournament_id) AS total FROM tournaments
                   LEFT JOIN tournament_registrations ON tournaments.id = tournament_registrations.tournament_id WHERE
                   tournaments.id = $1 AND guild_id = $2 GROUP BY tournaments.id;"""
        fetch = await ctx.db.fetchrow(query, int(tournament_id), ctx.guild.id)
        if not fetch:
            raise commands.BadArgument(f"I can't find an active tournament in this server for the ID: {tournament_id}")

        role_check = discord.utils.get(ctx.author.roles, id=fetch["role_id"])
        if role_check is None:
            raise commands.BadArgument(f"Only members having <@&{fetch['role_id']}> can cancel the tournament.")

        query_players = """SELECT * FROM tournament_registrations WHERE tournament_id = $1"""
        fetch_players = await ctx.db.fetch(query_players, int(fetch["id"]))
        if not fetch_players:
            raise commands.BadArgument(f"No one has registered yet for the `Tournament ID: {tournament_id}`")

        details_embed = []
        clan = await ctx.coc.get_clan(fetch["clan_tag"])
        embed = discord.Embed(
            title=f'{fetch["tournament_name"]}', color=ctx.author.color, timestamp=discord.utils.utcnow()
        )
        embed.description = (
            f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {fetch['requirements']}"
            f"\nRegistration Channel: <#{fetch['channel_id']}>\nFeed Channel: "
            f"<#{fetch['reporting_channel']}>\nMaximum Applications: {fetch['applications']}\n"
            f"Players Registered: {'0' if fetch['total'] is None else fetch['total']}\n"
            f"Started: {time_danny.format_relative(fetch['start_time'])}\nEnds: "
            f"{time_danny.format_relative(fetch['end_time'])}\nRole Managing: <@&{fetch['role_id']}>"
        )
        details_embed.append(embed)

        player_details = zip(
            [n[1] for n in fetch_players], [n[2] for n in fetch_players], [n[3] for n in fetch_players]
        )
        for player_tag, registered_at, user_id in player_details:
            player = await ctx.coc.get_player(player_tag)
            data = await self.player_details(player, user_id, registered_at)
            details_embed.append(data)
            pages = Pages(SimplePageSource(details_embed), ctx=ctx)
            await pages.start()

    @tournament.command()
    async def cancel(self, ctx, tournament_id=None):
        """Cancels the Tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament cancel 10`

        **Required Permissions**
        <:rec:783289641515089951>Must have a Tournament Managing Role.
        """

        if not tournament_id:
            raise commands.BadArgument("Please provide the tournament id with the command which you want to cancel.")

        if not tournament_id.isdigit():
            raise commands.BadArgument("Tournament ID must be a digit.")

        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)

        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, int(tournament_id), ctx.guild.id)
        if not fetch:
            raise commands.BadArgument(f"I can't find any tournament running in this server for the {tournament_id}")

        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)
        role_check = discord.utils.get(ctx.author.roles, id=fetch["role_id"])
        if role_check is None:
            raise commands.BadArgument(f"Only members having <@&{fetch['role_id']}> can cancel the tournament.")

        query = """UPDATE tournaments SET active = FALSE WHERE id = $1"""
        await ctx.db.execute(query, int(tournament_id))
        embed = discord.Embed(
            title="Success",
            description=f"Successfully cancelled `Tournament Id: {tournament_id}`",
            color=ctx.green,
            timestamp=discord.utils.utcnow(),
        )
        await ctx.send(embed=embed)

    @staticmethod
    async def tournament_embed_helper(ctx, data):
        clan = await ctx.coc.get_clan(data["clan_tag"])
        embed = discord.Embed(
            title=f'{data["tournament_name"]}(ID: {data["id"]})',
            color=ctx.author.color,
            timestamp=discord.utils.utcnow(),
        )
        embed.description = (
            f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {data['requirements']}"
            f"\nRegistration Channel: <#{data['channel_id']}>\nFeed Channel: "
            f"<#{data['reporting_channel']}>\nMaximum Applications: {data['applications']}\n"
            f"Started: {time_danny.format_relative(data['start_time'])}"
            f"\nEnded/Ends: {time_danny.format_relative(data['end_time'])}\nRole Managing: "
            f"<@&{data['role_id']}>\nMinimum Town Hall Level: {data['minimum_town_hall']}"
        )
        return embed

    @tournament.command()
    async def active(self, ctx):
        """Get the details of the active tournaments in the server.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament active`
        """

        query = """SELECT * FROM tournaments WHERE guild_id = $1 AND active IS TRUE ORDER BY end_time"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            raise commands.BadArgument("Can't find any active tournament in this server.")
        pages = []
        for data in fetch:
            page_data = await self.tournament_embed_helper(ctx, data)
            pages.append(page_data)
        pages = Pages(SimplePageSource(pages), ctx=ctx)
        await pages.start()

    @tournament.command()
    async def stats(self, ctx):
        """Get the statistic of all the tournaments in the server.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament stats`
        """

        query = """SELECT * FROM tournaments WHERE guild_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            raise commands.BadArgument("Can't find any tournament in this server.")
        pages = []
        for data in fetch:
            page_data = await self.tournament_embed_helper(ctx, data)
            pages.append(page_data)
        pages = Pages(SimplePageSource(pages), ctx=ctx)
        await pages.start()

    @tournament.command()
    async def info(self, ctx, tournament_id=None):
        """Get information about the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournament info 10`
        """

        if not tournament_id:
            raise commands.BadArgument(
                "Please provide the Tournament id for the tournament which info you would like " "to see"
            )
        if not tournament_id.isdigit():
            raise commands.BadArgument("Tournament ID must be a digit.")

        query = """SELECT tournaments.*, COUNT(tournament_registrations.tournament_id) AS total FROM tournaments
                   LEFT JOIN tournament_registrations ON tournaments.id = tournament_registrations.tournament_id WHERE
                   tournaments.id = $1 GROUP BY tournaments.id;"""
        fetch = await ctx.db.fetchrow(query, int(tournament_id))

        if not fetch:
            raise commands.BadArgument(f"I can't find any tournament for this server with the `ID: {tournament_id}`")

        clan = await ctx.coc.get_clan(fetch["clan_tag"])
        embed = discord.Embed(
            title=f'{fetch["tournament_name"]}(ID: {fetch["id"]})',
            color=ctx.author.color,
            timestamp=discord.utils.utcnow(),
        )
        embed.description = (
            f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {fetch['requirements']}"
            f"\nRegistration Channel: <#{fetch['channel_id']}>\nFeed Channel: "
            f"<#{fetch['reporting_channel']}>\n"
            f"Maximum Applications: {fetch['applications']}\nPlayers Registered: "
            f"{0 if fetch['total'] is None else fetch['total']}\nStarted: "
            f"{time_danny.format_relative(fetch['start_time'])}\nEnds: "
            f"{time_danny.format_relative(fetch['end_time'])}\nRole Managing:"
            f"<@&{fetch['role_id']}>\n"
            f"Minimum Town Hall Level: {fetch['minimum_town_hall']}"
        )
        await ctx.send(embed=embed)

    async def tournament_events(self, ctx, embed, player, tournament):
        embed.add_field(
            name="Tournament Details",
            value=f"Tournament Name: {tournament['tournament_name']}\n"
            f"Unique ID: {tournament['id']}\n"
            f"Registration Ends: {time_danny.format_relative(tournament['end_time'])}",
            inline=False,
        )
        embed.add_field(
            name="Player Discord Information",
            value=f"Discord Name: {ctx.author.name}\nDiscord User ID: {ctx.author.id}",
            inline=False,
        )
        embed.set_thumbnail(url=emojis.town_hall_thumbnail[player.town_hall])

        try:
            channel = tournament["reporting_channel"]
            channel = self.bot.get_channel(channel) or (await self.bot.fetch_channel(channel))
        except discord.HTTPException:
            return

        try:
            await channel.send(embed=embed)
        except discord.HTTPException:
            return

    @commands.Cog.listener()
    async def on_registered_player(self, ctx, tournament, player):
        embed = discord.Embed(color=ctx.green, timestamp=discord.utils.utcnow())
        embed.title = f"{player.name}({player.tag})"
        embed.url = player.share_link
        embed.description = "Player Registration"
        await self.tournament_events(ctx, embed, player, tournament)

    @commands.Cog.listener()
    async def on_unregistered_player(self, ctx, tournament, player):
        embed = discord.Embed(color=ctx.red, timestamp=discord.utils.utcnow())
        embed.title = f"{player.name}({player.tag})"
        embed.url = player.share_link
        embed.description = "Player Unregistered"
        await self.tournament_events(ctx, embed, player, tournament)

    @commands.Cog.listener()
    async def on_tournament_timer_complete(self, timer):
        try:
            channel = self.bot.get_channel(timer.channel) or (await self.bot.fetch_channel(timer.channel))
        except discord.HTTPException:
            return
        try:
            embed = discord.Embed(
                title="Registration Time Ended",
                description=f"Registration for {timer.name}(ID: {timer.id})has ended. No application "
                f"will be accepted now.",
                color=0x33CCFF,
            )
            await channel.send(f"Hello <@&{timer.role}>", embed=embed)
        except discord.HTTPException:
            return

    @commands.group()
    async def tournamentedit(self, ctx):
        """All commands related to editing the active tournament configuration"""

        if ctx.invoked_subcommand is None:
            await ctx.send_help("tournamentedit")

    @tournamentedit.command()
    @checks.manage_guild()
    async def townhall(self, ctx, tournament: TournamentConverter, town_hall):
        """Edits the minimum required townhall level for the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`TownHall Level` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit townhall 10 13`
        It will change the minimum required townhall level for the tournament of `ID: 10` and changes it to `13`.

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """
        check, tournament_id = tournament
        if check is True:
            if not town_hall.isdigit():
                raise commands.BadArgument("Townhall level must be a digit.")

            if 3 > town_hall > 14:
                raise commands.BadArgument("Townhall level must be in between of 3-14")

            query = """UPDATE tournaments SET minimum_town_hall = $1 WHERE id = $2"""
            await ctx.db.execute(query, town_hall, tournament_id)
            await ctx.send(f"Successfully edited minimum required townhall for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def endtime(
        self, ctx, tournament: TournamentConverter, *, time: time_danny.UserFriendlyTime(commands.clean_content)
    ):
        """Edits the end time of the tournament.
        **It will edit the time from the current time.** Do this only when you know what you are doing.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Time` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit endtime 10 1 week`
        It will change the end time of the tournament of `ID: 10` and changes it to end after `1 week from now`.

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            query = """UPDATE tournaments SET end_time = $1 WHERE id = $2"""
            await ctx.db.execute(query, time.dt, tournament_id)
            await ctx.send(f"Successfully edited the end time for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def feedchannel(self, ctx, tournament: TournamentConverter, channel: discord.TextChannel):
        """Edits the feed channel for the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Channel` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit feedchannel 10 #channel`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            query = """UPDATE tournaments SET reporting_channel = $1 WHERE id = $2"""
            await ctx.db.execute(query, channel.id, tournament_id)
            await ctx.send(f"Successfully edited the feed channel for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def registrationchannel(self, ctx, tournament: TournamentConverter, channel: discord.TextChannel):
        """Edits the registration channel for the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Channel` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit registrationchannel 10 #channel`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            query = """UPDATE tournaments SET channel_id = $1 WHERE id = $2"""
            await ctx.db.execute(query, channel.id, tournament_id)
            await ctx.send(f"Successfully edited the registration channel for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def application(self, ctx, tournament: TournamentConverter, applications):
        """Edits the maximum number of applications for the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Applications` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit applications 10 20`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            if not applications.isdigit():
                raise commands.BadArgument("Applications number must be a digit.")

            query = """UPDATE tournaments SET applications = $1 WHERE id = $2"""
            await ctx.db.execute(query, applications, tournament_id)
            await ctx.send(f"Successfully edited the maximum applications for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def role(self, ctx, tournament: TournamentConverter, role: discord.Role):
        """Edits the managing role for the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Role` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit role 10 @role`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            query = """UPDATE tournaments SET role_id = $1 WHERE id = $2"""
            await ctx.db.execute(query, role.id, tournament_id)
            await ctx.send(f"Successfully edited the managing role for the `Tournament ID: {tournament_id}`")

    @tournamentedit.command()
    @checks.manage_guild()
    async def requirements(self, ctx, tournament: TournamentConverter, *, requirements):
        """Edits the requirements of the tournament.

        **Arguments**
        <:don:822863655267074068>`Tournament ID` - **Required**
        <:don:822863655267074068>`Requirements` - **Required**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}tournamentedit requirements 10 My new requirements are..`

        **Required Permissions**
        <:rec:783289641515089951>Manage Server
        """

        check, tournament_id = tournament
        if check is True:
            query = """UPDATE tournaments SET requirements = $1 WHERE id = $2"""
            await ctx.db.execute(query, requirements, tournament_id)
            await ctx.send(f"Successfully edited the requirements for the `Tournament ID: {tournament_id}`")


async def setup(bot):
    await bot.add_cog(Tournament(bot))
