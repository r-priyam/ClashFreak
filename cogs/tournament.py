import asyncio
import datetime
import logging

import asyncpg
import coc
import discord
from discord.ext import commands

from cogs.utils import checks
from cogs.utils import emojis
from cogs.utils import player_data
from cogs.utils import time_danny
from cogs.utils.paginator import EmbedPages
from cogs.utils.verification import clan_verification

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
    def __init__(self, bot):
        self.bot = bot
        self._have_data = asyncio.Event(loop=bot.loop)
        self._current_timer = None
        self._task = bot.loop.create_task(self.dispatch_timers())

    def cog_unload(self):
        self._task.cancel()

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

    async def create_tournament(self, *args, **kwargs):
        try:
            connection = kwargs.pop('connection')
        except KeyError:
            connection = self.bot.db

        delta = (kwargs.get('end_time') - datetime.datetime.utcnow()).total_seconds()

        query = """INSERT INTO tournaments (clan_tag, tournament_name, start_time, guild_id, channel_id, author_id,
                   requirements, active, reporting_channel, applications, role_id, minimum_town_hall, end_time) VALUES
                   ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13) RETURNING id;
                """

        row = await connection.fetchrow(query, *args, kwargs.get('end_time'))

        if delta <= (86400 * 40):  # 40 days
            self._have_data.set()

        if self._current_timer and kwargs.get('end_time') < self._current_timer.expires:
            self._task.cancel()
            self._task = self.bot.loop.create_task(self.dispatch_timers())

        return row[0]

    @commands.group(invoke_without_command=True)
    async def tournament(self, ctx):
        embed = discord.Embed(title='Commands Available for Tournament')
        embed.add_field(name='Tournament Start/Stop',
                        value=f"`{ctx.prefix}tournament create Tournament Name `\n"
                              f"`{ctx.prefix}tournament cancel Tournament ID   `\n",
                        inline=False)
        embed.add_field(name='Tournament Register/UnRegister',
                        value=f"`{ctx.prefix}tournament register ID PlayerTag  `\n"
                              f"`{ctx.prefix}tournament unregister ID PlayerTag`",
                        inline=False)
        embed.add_field(name='Tournament Misc',
                        value=f"`{ctx.prefix}tournament info ID         `\n"
                              f"`{ctx.prefix}tournament applications ID `\n"
                              f"`{ctx.prefix}tournament stats           `\n"
                              f"`{ctx.prefix}tournament active          `\n"
                              f"`{ctx.prefix}tournament help            `\n"
                              f"Need Help? **[Join Bot Support Server](https://discord.gg/VmK3hQmysq)**",
                        inline=False)
        await ctx.send(embed=embed)

    async def wait_helper(self, ctx):
        def check(msg):
            return msg.author == ctx.author and ctx.channel == msg.channel

        try:
            message_wait = await self.bot.wait_for('message', check=check, timeout=120.0)
        except asyncio.TimeoutError:
            await ctx.send('You took too long, Please run the command again.')
            return
        return message_wait.content

    async def embed_builder(self, ctx, title, question):
        embed = discord.Embed(color=0x5dade2, timestamp=datetime.datetime.utcnow())
        embed.title = str(title)
        embed.description = str(question)
        embed.set_footer(text='You Have 2 Minutes To Answer', icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=embed)

    @tournament.command()
    @checks.manage_guild()
    @commands.cooldown(3, 120, commands.BucketType.user)
    async def create(self, ctx, *, tournament_name=None):
        if tournament_name is None:
            return await ctx.send(f'**Please provide Tournament Name with command. Correct way is - '
                                  f'{ctx.prefix}tournament create Tournament Name**')

        query = """SELECT count(*) FROM tournaments WHERE guild_id = $1 AND active IS TRUE"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if len([n[0] for n in fetch]) == 4:
            return await ctx.send(
                embed=ctx.error_helper.error_embed('Only 4 Active tournaments is allowed per server.\n'
                                                   'If you want to start extra please disable one of '
                                                   'them.'))

        embed = discord.Embed(title='Important FAQ\'s',
                              description="**Process will start in next 10 seconds.**\n\n1. When asked about the End "
                                          "Time you have to provide the time in Short Format. Ex: 1 day = 1d, 10hours "
                                          "= 10h, 7 days = 7d or 1week.\n2. When asked about a channel type `#` in chat"
                                          " and mention the channel or send the exact name of a channel.\n3. When asked"
                                          " about a role tag the role itself or send the exact name of a role",
                              color=0xff8566)
        await ctx.send(embed=embed)
        await asyncio.sleep(10)

        title = 'Question 1'
        question = 'Please send the Clan Tag for which you would like to start the Tournament'
        await self.embed_builder(ctx, title, question)
        clan_tag = await self.wait_helper(ctx)
        if clan_tag is None:
            return
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except (coc.NotFound, coc.InvalidArgument):
            return await ctx.send(embed=ctx.error_helper.error_embed('No Clan Exist with the provided Clan Tag, '
                                                                     'Please check your Tag and run command again'))
        clan_check = await clan_verification(self, ctx, clan)
        if clan_check is True:
            pass
        else:
            return await ctx.send(embed=clan_check)

        title = 'Question 2'
        question = 'Please provide the requirements for the Tournament!'
        await self.embed_builder(ctx, title, question)
        requirements = await self.wait_helper(ctx)
        if requirements is None:
            return

        title = 'Question 3'
        question = 'When does Tournament registration will stop? **Should be Greater than 30 minutes**'
        await self.embed_builder(ctx, title, question)
        stop_time = await self.wait_helper(ctx)
        if stop_time is None:
            return
        converted_time = await time_danny.UserFriendlyTime().convert(ctx, stop_time)
        delta = (converted_time.dt - datetime.datetime.utcnow()).total_seconds()
        if delta <= 1750:
            return await ctx.send('End time must be greater than 30 minutes')

        title = 'Question 4'
        question = 'What\'s the maximum number of applications for the Tournament? **NOTE: Answer must be an Integer' \
                   ', Ex: 10, 20 etc**\n'
        await self.embed_builder(ctx, title, question)
        applications = await self.wait_helper(ctx)
        if applications is None:
            return
        else:
            if not str(applications).isdigit():
                return await ctx.send('Applications max number should be in Digit, Please run the command again..')

        title = 'Question 5'
        question = 'Please provide the exact Channel Name or Tag the Channel itself to post the details when someone ' \
                   'will register for the Tournament.'
        await self.embed_builder(ctx, title, question)
        feed = await self.wait_helper(ctx)
        if feed is None:
            return
        feed_channel = await commands.TextChannelConverter().convert(ctx, feed)

        title = 'Question 6'
        question = 'Please provide the exact Channel Name or Tag the Channel itself where i will accept the ' \
                   'Applications for the Tournament.'
        await self.embed_builder(ctx, title, question)
        apply = await self.wait_helper(ctx)
        if apply is None:
            return
        apply_channel = await commands.TextChannelConverter().convert(ctx, apply)

        title = 'Question 7'
        question = 'Please provide the Exact Role Name or Tag Role Itself which will have the **Admin** powers for ' \
                   'the Tournament'
        await self.embed_builder(ctx, title, question)
        role_details = await self.wait_helper(ctx)
        if role_details is None:
            return
        role = await commands.RoleConverter().convert(ctx, role_details)

        title = 'Question 8'
        question = 'What is the minimum TownHall level to accept the applications? Ex: 12'
        await self.embed_builder(ctx, title, question)
        min_town_hall = await self.wait_helper(ctx)
        if min_town_hall is None:
            return
        if int(min_town_hall) not in range(3, 15):
            return await ctx.send('Townhall level must be a number and should be in between of 3-14')

        unique_id = await self.create_tournament(clan.tag, tournament_name, datetime.datetime.utcnow(),
                                                 ctx.guild.id, apply_channel.id, ctx.author.id, requirements,
                                                 True, feed_channel.id, int(applications), role.id, int(min_town_hall),
                                                 end_time=converted_time.dt)

        e = discord.Embed(title='Tournament Created', colour=ctx.green, timestamp=datetime.datetime.utcnow())
        e.description = f"Clan Details: {clan.name} ({clan.tag})\nTournament Name: {tournament_name}\n" \
                        f"Requirements: {requirements}\nRegistration End Time: In " \
                        f"{time_danny.human_timedelta(converted_time.dt)}\nApply Channel: {apply_channel.mention}\n" \
                        f"Application Feed: {feed_channel.mention}\n Role Managing: {role.mention}"
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon_url)
        await ctx.send(f'**Tournament Unique ID: {unique_id}**', embed=e)

    @staticmethod
    def verification_embed():
        e = discord.Embed(title="Account Verification",
                          description="Please send me your COC account API token.\n"
                                      "To get your account API token follow the steps mentioned below:\n"
                                      "1. Open the Account which you are trying to link with the bot.\n"
                                      "2. **Go to Account settings and click on More Settings**\n"
                                      "3. Scroll to the **Bottom** of More Settings and click on **Show** to get API "
                                      "Token.\n4. Click on **Copy** and paste it here in this channel.\n"
                                      "**You have 5 minutes to complete this!**", colour=0x95a5a6)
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
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def register(self, ctx, tournament_id=None, player_tag=None):
        if tournament_id is player_tag is None:
            return await ctx.send(f'**Please provide both the arguments with command. Correct way is - '
                                  f'{ctx.prefix}tournament register TournamentID PlayerTag**')
        elif tournament_id.isdigit():
            tournament_id = int(tournament_id)
        else:
            return await ctx.send('Expected integer type Tournament ID, Provide me the correct Tournament ID please!\n'
                                  f'Run {ctx.prefix}tournament active to get a list of ongoing tournaments with ID.')
        try:
            player_tag = coc.utils.correct_tag(player_tag)

            if not coc.utils.is_valid_tag(player_tag):
                return await ctx.send('Seems that Player Tag is not correct, Cross check your tag')
        except:
            return await ctx.send(embed=ctx.error_helper.error_embed('Please provide the Player Tag with the command'))
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            return await ctx.send("Can't find any Player with the provided tag, Cross check your tag")

        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, tournament_id, ctx.guild.id)
        if not fetch:
            return await ctx.send(embed=ctx.error_helper.error_embed(f'No Tournament with the ID: {tournament_id} is '
                                                                     f'initiated in this server'))

        if player.town_hall < fetch['minimum_town_hall']:
            await ctx.send(f'Your Town Hall level is low to register for the tournament. You must have minimum of '
                           f'{fetch["minimum_town_hall"]} to register.')
            return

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

                if not ctx.guild.chunked:
                    await ctx.guild.chunk(cache=True)
                role = await commands.RoleConverter().convert(ctx, str(fetch['role_id']))
                for member in role.members:
                    if member.id == ctx.author.id:
                        await self.register_player(ctx, fetch, player)
                        return

                query_player = """SELECT tag FROM players WHERE user_id = $1"""
                fetch_player = await ctx.db.fetch(query_player, ctx.author.id)
                if not fetch_player:
                    await ctx.send(embed=self.verification_embed())
                    try:
                        api_token = await self.bot.wait_for("message", check=check, timeout=600.0)
                    except asyncio.TimeoutError:
                        return await ctx.send("Time ran out, please run the command again!")
                    verify = await ctx.coc.verify_player_token(player.tag, api_token.content.strip())
                    if verify:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=ctx.error_helper.error_embed('Verification Failed, Please provide the correct '
                                                                      'API Token.'))
                    return
                else:
                    if player.tag in [n[0] for n in fetch_player]:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=self.verification_embed())
                    try:
                        api_token = await self.bot.wait_for("message", check=check, timeout=600.0)
                    except asyncio.TimeoutError:
                        return await ctx.send("Time ran out, please run the command again!")
                    verify = await ctx.coc.verify_player_token(player.tag, api_token.content.strip())
                    if verify:
                        return await self.register_player(ctx, fetch, player)
                    await ctx.send(embed=ctx.error_helper.error_embed('Verification Failed, Please provide the correct '
                                                                      'API Token.'))
                    return
            await ctx.send(embed=ctx.error_helper.error_embed(f'Provided player tag is already Enrolled for the '
                                                              f'{fetch["tournament_name"]}'))
        elif ctx.guild.id == fetch['guild_id'] and ctx.channel.id != fetch['channel_id']:
            await ctx.send(f"You are running this command in wrong channel. Registration can only be done in "
                           f"<#{fetch['channel_id']}>")

    @tournament.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def unregister(self, ctx, tournament_id=None, player_tag=None):
        if tournament_id is player_tag is None:
            return await ctx.send(f'**Please provide both the arguments with command. Correct way is - '
                                  f'{ctx.prefix}tournament unregister TournamentID PlayerTag**')
        elif tournament_id.isdigit():
            tournament_id = int(tournament_id)
        else:
            return await ctx.send('Expected integer type Tournament ID, Provide me the correct Tournament ID please!\n'
                                  f'Run {ctx.prefix}tournament active to get a list of ongoing tournaments with ID.')

        try:
            player_tag = coc.utils.correct_tag(player_tag)
            if not coc.utils.is_valid_tag(player_tag):
                return await ctx.send('Seems that Player Tag is not correct, Cross check your tag')
        except:
            return await ctx.send(embed=ctx.error_helper.error_embed('Please provide the Player Tag with the command'))
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            return await ctx.send("Can't find any Player with the provided tag, Cross check your tag")

        query = """SELECT tournament_registrations.*, tournaments.active, tournaments.guild_id, tournaments.id,
                   tournaments.tournament_name, tournaments.end_time, tournaments.reporting_channel, tournaments.role_id
                   FROM tournament_registrations LEFT JOIN tournaments ON tournament_registrations.tournament_id =
                   tournaments.id WHERE tournament_registrations.tournament_id = $1 AND
                   tournament_registrations.player_tag = $2;
                """
        fetch = await ctx.db.fetchrow(query, tournament_id, player.tag)
        if fetch:
            if ctx.author.id == fetch['user_id'] and ctx.guild.id == fetch['guild_id'] and fetch['active'] is True:
                query = """DELETE FROM tournament_registrations WHERE player_tag = $1"""
                await ctx.db.execute(query, player.tag)
                embed = discord.Embed(title='Success',
                                      description=f'Removed Player From Tournament Name: {fetch["tournament_name"]}\n'
                                                  f'Player Name: {player.name}\nPlayer Tag: {player.tag}\nDiscord User '
                                                  f'ID: {ctx.author.id}',
                                      color=ctx.green)
                await ctx.send(embed=embed)
                self.bot.dispatch('unregistered_player', ctx, fetch, player)
            else:
                if not ctx.guild.chunked:
                    await ctx.guild.chunk(cache=True)
                role = await commands.RoleConverter().convert(ctx, str(fetch['role_id']))
                for member in role.members:
                    if member.id == ctx.author.id:
                        query = """DELETE FROM tournament_registrations WHERE player_tag = $1"""
                        await ctx.db.execute(query, player.tag)
                        embed = discord.Embed(title='Success',
                                              description=f'Removed Player From Tournament Name: {fetch["tournament_name"]}\n'
                                                          f'Player Name: {player.name}\nPlayer Tag: {player.tag}\nDiscord User '
                                                          f'ID: {ctx.author.id}',
                                              color=ctx.green)
                        await ctx.send(embed=embed)
                        self.bot.dispatch('unregistered_player', ctx, fetch, player)
                        return
                embed = ctx.error_helper.error_embed(
                    f"The one who registered can only unregister or Only members having"
                    f" {role.mention} can!")
                await ctx.send(embed=embed)
        else:
            embed = ctx.error_helper.error_embed(f"{player_tag} is currently not registered for the Tournament ID: "
                                                 f"{tournament_id}")
            await ctx.send(embed=embed)

    @staticmethod
    async def player_details(player, discord_details, registered_at):
        league_best = player_data.league_emoji(player.best_trophies)
        clan_details = f"[{player.clan}]({player.clan.share_link})" if player.clan else 'Not In Clan'
        embed = discord.Embed()
        embed.description = f"**[{player.name} - {player.tag}]({player.share_link})**\n" \
                            f"<:xp:771745710739423242>**`{player.exp_level}`** {emojis.league[player.league.name]}**" \
                            f"`{player.trophies}`** :star:**`{player.war_stars}`**\n\n**Clan**\n**{clan_details}**\n" \
                            f"**Position**\n{emojis.position[str(player.role)]}`{str(player.role)}`\n**Best Trophies**" \
                            f"\n{league_best} `{player.best_trophies}`\n**Received/Donated**\n`[{player.received}/" \
                            f"{player.donations}]`\n**Attack Wins / Defense Wins**\n`[{player.attack_wins} / " \
                            f"{player.defense_wins}]`"
        embed.add_field(name='Registration Details',
                        value=f"Discord Details: <@{discord_details}>(ID: {discord_details})\n"
                              f"Registration Time: {time_danny.human_timedelta(registered_at)}")
        embed.set_thumbnail(url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        return embed

    @tournament.command()
    async def applications(self, ctx, tournament_id=None):
        if tournament_id is None:
            return await ctx.send(f'**Please provide Tournament ID with command. Correct way is - '
                                  f'{ctx.prefix}tournament applications Tournament ID**')
        elif tournament_id.isdigit():
            tournament_id = int(tournament_id)
        else:
            return await ctx.send('Expected integer type Tournament ID, Provide me the correct Tournament ID please!\n'
                                  f'Run {ctx.prefix}tournament active to get a list of ongoing tournaments with ID.')

        query = """SELECT tournaments.*, COUNT(tournament_registrations.tournament_id) AS total FROM tournaments
                   LEFT JOIN tournament_registrations ON tournaments.id = tournament_registrations.tournament_id WHERE
                   tournaments.id = $1 GROUP BY tournaments.id;"""
        fetch = await ctx.db.fetchrow(query, tournament_id)
        if not fetch:
            return
        elif fetch['guild_id'] == ctx.guild.id:
            if not ctx.guild.chunked:
                await ctx.guild.chunk(cache=True)
            role = await commands.RoleConverter().convert(ctx, str(fetch['role_id']))
            for member in role.members:
                if member.id == ctx.author.id:
                    query_players = """SELECT * FROM tournament_registrations WHERE tournament_id = $1"""
                    fetch_players = await ctx.db.fetch(query_players, int(fetch['id']))
                    details_embed = []
                    clan = await ctx.coc.get_clan(fetch["clan_tag"])
                    embed = discord.Embed(title=f'{fetch["tournament_name"]}', color=ctx.author.color,
                                          timestamp=datetime.datetime.utcnow())
                    embed.description = f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {fetch['requirements']}" \
                                        f"\nRegistration Channel: <#{fetch['channel_id']}>\nFeed Channel: " \
                                        f"<#{fetch['reporting_channel']}>\nMaximum Applications: {fetch['applications']}\n" \
                                        f"Players Registered: {'0' if fetch['total'] is None else fetch['total']}\n" \
                                        f"Started: {time_danny.human_timedelta(fetch['start_time'])}\nEnds In: " \
                                        f"{time_danny.human_timedelta(fetch['end_time'])}\nRole Managing: " \
                                        f"<@&{fetch['role_id']}>"
                    details_embed.append(embed)

                    player_details = zip([n[1] for n in fetch_players], [n[2] for n in fetch_players],
                                         [n[3] for n in fetch_players])
                    for player_tag, registered_at, user_id in player_details:
                        player = await ctx.coc.get_player(player_tag)
                        data = await self.player_details(player, user_id, registered_at)
                        details_embed.append(data)
                    pages = EmbedPages(ctx, entries=details_embed, per_page=1)
                    await pages.paginate()
                    return
            embed = ctx.error_helper.error_embed(f"Only members having {role.mention} role can view the tournament "
                                                 f"applications")
            await ctx.send(embed=embed)

    @tournament.command()
    async def cancel(self, ctx, tournament_id=None):
        if not tournament_id:
            return await ctx.send("Please provide the tournament id with the command which you want to cancel.")
        elif tournament_id.isdigit():
            tournament_id = int(tournament_id)
        else:
            return await ctx.send('Expected integer type Tournament ID, Provide me the correct Tournament ID please!\n'
                                  f'Run {ctx.prefix}tournament active to get a list of ongoing tournaments with ID.')
        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)

        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetchrow(query, tournament_id, ctx.guild.id)
        if not fetch:
            embed = ctx.error_helper.error_embed(f"I can't find any tournament running in this server for the "
                                                 f"{tournament_id}")
            return await ctx.send(embed=embed)

        if not ctx.guild.chunked:
            await ctx.guild.chunk(cache=True)
        role = await commands.RoleConverter().convert(ctx, str(fetch['role_id']))
        for member in role.members:
            if member.id == ctx.author.id:
                query = """UPDATE tournaments SET active = FALSE WHERE id = $1"""
                await ctx.db.execute(query, tournament_id)
                embed = discord.Embed(title='Success', description=f"Successfully cancelled {tournament_id}.",
                                      color=ctx.green, timestamp=datetime.datetime.utcnow())
                await ctx.send(embed=embed)
                return
        embed = ctx.error_helper.error_embed(f"Only members having {role.mention} can cancel the tournament.")
        await ctx.send(embed=embed)

    @staticmethod
    async def tournament_embed_helper(ctx, data):
        clan = await ctx.coc.get_clan(data["clan_tag"])
        embed = discord.Embed(title=f'{data["tournament_name"]}(ID: {data["id"]})', color=ctx.author.color,
                              timestamp=datetime.datetime.utcnow())
        embed.description = f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {data['requirements']}" \
                            f"\nRegistration Channel: <#{data['channel_id']}>\nFeed Channel: " \
                            f"<#{data['reporting_channel']}>\nMaximum Applications: {data['applications']}\n" \
                            f"Started: {time_danny.human_timedelta(data['start_time'])}" \
                            f"\nEnded/Ends In: {time_danny.human_timedelta(data['end_time'])}\nRole Managing: " \
                            f"<@&{data['role_id']}>"
        return embed

    @tournament.command()
    async def active(self, ctx):
        query = """SELECT * FROM tournaments WHERE guild_id = $1 AND active IS TRUE ORDER BY end_time"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            embed = ctx.error_helper.error_embed("Can't find any active tournament in this server.")
            return await ctx.send(embed=embed)
        pages = []
        for data in fetch:
            page_data = await self.tournament_embed_helper(ctx, data)
            pages.append(page_data)
        pages = EmbedPages(ctx, entries=pages, per_page=1)
        await pages.paginate()

    @tournament.command()
    async def stats(self, ctx):
        query = """SELECT * FROM tournaments WHERE guild_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.guild.id)
        if not fetch:
            embed = ctx.error_helper.error_embed("Can't find any tournament in this server.")
            return await ctx.send(embed=embed)
        pages = []
        for data in fetch:
            page_data = await self.tournament_embed_helper(ctx, data)
            pages.append(page_data)
        pages = EmbedPages(ctx, entries=pages, per_page=1)
        await pages.paginate()

    @tournament.command()
    async def info(self, ctx, tournament_id: int = None):
        if not tournament_id:
            return await ctx.send(
                "Please provide the Tournament id for the tournament which info you would like to see")
        query = """SELECT tournaments.*, COUNT(tournament_registrations.tournament_id) AS total FROM tournaments
                           LEFT JOIN tournament_registrations ON tournaments.id = tournament_registrations.tournament_id WHERE
                           tournaments.id = $1 GROUP BY tournaments.id;"""
        fetch = await ctx.db.fetchrow(query, tournament_id)

        if ctx.guild.id == fetch['guild_id']:
            clan = await ctx.coc.get_clan(fetch["clan_tag"])
            embed = discord.Embed(title=f'{fetch["tournament_name"]}(ID: {fetch["id"]})', color=ctx.author.color,
                                  timestamp=datetime.datetime.utcnow())
            embed.description = f"Clan Details: [{clan}]({clan.share_link})\nRequirements: {fetch['requirements']}" \
                                f"\nRegistration Channel: <#{fetch['channel_id']}>\nFeed Channel: " \
                                f"<#{fetch['reporting_channel']}>\nMaximum Applications: {fetch['applications']}\n" \
                                f"Players Registered: {'0' if fetch['total'] is None else fetch['total']}\n" \
                                f"Started: {time_danny.human_timedelta(fetch['start_time'])}" \
                                f"\nEnds In: {time_danny.human_timedelta(fetch['end_time'])}\nRole Managing: " \
                                f"<@&{fetch['role_id']}>"
            await ctx.send(embed=embed)
        else:
            await ctx.send(f'I can\'t find any tournament for this server with the ID {tournament_id}')

    # @tournament.command()
    # async def editlevel(self, ctx, tournament_id: int = None):
    #     if not tournament_id:
    #         return await ctx.send(
    #             "Please provide the Tournament id for the tournament which Townhall Level you would like to edit.")
    #
    #     query = """SELECT tournaments.*, COUNT(tournament_registrations.tournament_id) AS total FROM tournaments
    #                                LEFT JOIN tournament_registrations ON tournaments.id = tournament_registrations.tournament_id WHERE
    #                                tournaments.id = $1 GROUP BY tournaments.id;"""
    #     fetch = await ctx.db.fetchrow(query, tournament_id)
    #
    #     if ctx.guild.id == fetch['guild_id']:
    #         await ctx.send('Please send the minimum townhall level to edit for the tournament. You have 2 minutes to '
    #                        'respond. Ex: 13')
    #
    #         def check(msg):
    #             return msg.author == ctx.author and ctx.channel == msg.channel
    #
    #         try:
    #             user_response = await self.bot.wait_for('message', check=check, timeout=120.0)
    #         except asyncio.TimeoutError:
    #             await ctx.send('You took too long, Please run the command again.')
    #             return
    #
    #         if user_response.content not in range(3, 15):
    #             return await ctx.send('Townhall level must be in between of 3-14.')
    #
    #         query = """UPDATE tournaments SET minimum_town_hall = $1 WHERE id = $1"""
    #         await ctx.db.execute(query, tournament_id)
    #     else:
    #         await ctx.send(f'I can\'t find any tournament for this server with the ID {tournament_id}')

    @tournament.command()
    async def help(self, ctx):
        embed = discord.Embed(title='Tournament Help', description=TOURNAMENT_HELP, color=ctx.author.color)
        await ctx.send(embed=embed)

    async def tournament_events(self, ctx, embed, player, tournament):
        embed.add_field(name='Tournament Details',
                        value=f"Tournament Name: {tournament['tournament_name']}\n"
                              f"Unique ID: {tournament['id']}\n"
                              f"Registration Ends In: {time_danny.human_timedelta(tournament['end_time'])}",
                        inline=False)
        embed.add_field(name='Player Discord Information',
                        value=f"Discord Name: {ctx.author.name}\nDiscord User ID: {ctx.author.id}",
                        inline=False)
        embed.set_thumbnail(url=emojis.town_hall_thumbnail[player.town_hall])

        try:
            channel = tournament['reporting_channel']
            channel = self.bot.get_channel(channel) or (await self.bot.fetch_channel(channel))
        except discord.HTTPException:
            return

        try:
            await channel.send(embed=embed)
        except discord.HTTPException:
            return

    @commands.Cog.listener()
    async def on_registered_player(self, ctx, tournament, player):
        embed = discord.Embed(color=0x4c9a48, timestamp=datetime.datetime.utcnow())
        embed.title = f'{player.name}({player.tag})'
        embed.url = player.share_link
        embed.description = 'Player Registration'
        await self.tournament_events(ctx, embed, player, tournament)

    @commands.Cog.listener()
    async def on_unregistered_player(self, ctx, tournament, player):
        embed = discord.Embed(color=ctx.red, timestamp=datetime.datetime.utcnow())
        embed.title = f'{player.name}({player.tag})'
        embed.url = player.share_link
        embed.description = 'Player Unregistered'
        await self.tournament_events(ctx, embed, player, tournament)

    @commands.Cog.listener()
    async def on_tournament_timer_complete(self, timer):
        try:
            channel = self.bot.get_channel(timer.channel) or (await self.bot.fetch_channel(timer.channel))
        except discord.HTTPException:
            return
        try:
            embed = discord.Embed(title='Registration Time Ended',
                                  description=f'Registration for {timer.name}(ID: {timer.id})has Ended. No Application '
                                              f'will be Accepted Now.',
                                  color=0x33ccff)
            await channel.send(f'Hello <@&{timer.role}>', embed=embed)
        except discord.HTTPException:
            return


def setup(bot):
    bot.add_cog(Tournament(bot))
