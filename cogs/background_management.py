import asyncio
import copy
import itertools
import logging
import time
from datetime import datetime, timedelta

import coc
import discord
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import tasks, commands

from cogs.utils.colours import clan_embed_colour
from cogs.utils.donation_log_helper import SlimDonationEvent2, get_detailed_log
from cogs.utils.emojis import league, heroes, town_hall_emojis, labels, town_hall_thumbnail
from cogs.utils.player_helper import home_hero_max
from cogs.utils.tasks_helper import embed_update, donation_board

log = logging.getLogger(__name__)
IST = pytz.timezone('Asia/Kolkata')


class LogConfig:
    __slots__ = ('bot', 'guild_id', 'channel_id', 'interval', 'toggle', 'type', 'detailed')

    def __eq__(self, other):
        return isinstance(other, self.__class__) and self.channel_id == other.channel_id and self.type == other.type

    def __init__(self, *, bot, record):
        self.bot = bot

        self.guild_id: int = record['guild_id']
        self.channel_id: int = record['channel_id']
        self.interval: timedelta = record['interval']
        self.toggle: bool = record['toggle']
        self.type: str = record['type']
        self.detailed: bool = record['detailed']

    @property
    def guild(self) -> discord.Guild:
        return self.bot.get_guild(self.guild_id)

    @property
    def channel(self) -> discord.TextChannel:
        return self.bot.get_channel(self.channel_id)

    @property
    def seconds(self) -> float:
        return self.interval.total_seconds()


class CustomClanMember(coc.ClanMember):
    def _from_data(self, data: dict) -> None:
        data_get = data.get
        self.exp_level = data_get("expLevel")
        self.trophies = data_get("trophies")
        self.versus_trophies = data_get("versusTrophies")
        self.donations = data_get("donations")
        self.received = data_get("donationsReceived")
        self.league_id = data_get("league", {}).get("id", None)


class Background_Management(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tags_updater.start()
        self.clan_embed.start()
        self.donation_board.start()
        self.clan_trophies.start()
        self.bot.coc_events.add_events(self.on_clan_member_join)
        self.bot.coc_events.add_events(self.on_clan_member_leave)

        listeners = (
            self.on_clan_member_donation,
            self.on_clan_member_received,
            self.dispatch_callbacks,
        )
        self.bot.coc_donation.add_events(*listeners)
        loop = asyncio.get_event_loop()
        self.donation_log_batch_lock = asyncio.Lock(loop=loop)
        self.donation_log_batch_data = []

        self.bot.scheduler.add_job(self.check_last_online, CronTrigger(hour='18', minute='45', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.new_board, CronTrigger(day="22", hour='01', minute='30', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.delete_cg_data, CronTrigger(day="22", hour='01', minute='50', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.reset_cg_data, CronTrigger(day="22", hour='02', minute='00', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.test,
                                   CronTrigger(day="27", hour='05', minute='30', second='00', timezone=IST))

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_clan_member_join,
                                          self.on_clan_member_leave)
        self.clan_embed.cancel()
        self.donation_board.cancel()
        self.bot.scheduler.remove_job(self.new_board,
                                      self.reset_cg_data)

    @tasks.loop(seconds=5)
    async def tags_updater(self):
        await self.bot.wait_until_ready()
        self.bot.coc_events.add_clan_updates(*self.bot.clan_member_logs_tags)
        self.bot.coc_last_online.add_clan_updates(*self.bot.last_online_tags)
        self.bot.coc_donation.add_clan_updates(*self.bot.clan_donation_tags)

    async def test(self):
        query = "SELECT DISTINCT player_tag FROM last_online_data"
        fetch = await self.bot.db.fetch(query)

        query = """UPDATE last_online_data
                                  SET donations   = x.fin + x.sic
                                  FROM (SELECT x.player_tag, x.fin, x.sic
                                  FROM jsonb_to_recordset($1::jsonb)
                                  AS x (player_tag TEXT, fin INTEGER, sic INTEGER))
                                  AS x WHERE last_online_data.player_tag = x.player_tag
                                               """
        to_insert = []
        print(f'Starting loop for player updates. {len(fetch)} players to update!')
        start = time.perf_counter()
        async for player in self.bot.coc.get_players((n[0] for n in fetch), update_cache=False):
            to_insert.append({
                'player_tag': player.tag,
                'fin': player.get_achievement('Friend in Need').value,
                'sic': player.get_achievement('Sharing is caring').value
            })
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_insert)
        print(f'Loop for event updates finished. Took {(time.perf_counter() - start) * 1000}ms')

    async def new_board(self):
        """
        Function to send new boards for clan games per month. Triggers at 22th day of the month at 1:30 am IST.
        """
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL")
        clan_details = {n["clan_tag"]: n["channel_id"] for n in query}
        for x, y in clan_details.items():
            clan = await self.bot.coc_events_imp.get_clan(x)
            e = discord.Embed(description=f"Clan Games scoreboard for {datetime.now().strftime('%B')}.\n"
                                          f"Data will be updated soon!", colour=0x7289da)
            e.set_author(name=clan.name, icon_url=clan.badge.url)
            try:
                await asyncio.sleep(0.5)
                m = await self.bot.get_channel(y).send(embed=e)
                await self.bot.db.execute("UPDATE clan_cg_board SET message_id=$1 WHERE clan_tag=$2", m.id, x)
            except (discord.Forbidden, discord.NotFound, AttributeError):
                await self.bot.db.execute("UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1", x)
        print('All new board have been implemented and database updated')

    async def delete_cg_data(self):
        """
        Function to delete all the clan games data available in the database. I have plans to not delete them anyways.
        """
        await self.bot.db.execute("""DELETE FROM clan_games_points WHERE player_name IS NOT NULL""")
        print('All clan games point deleted')

    async def reset_cg_data(self):
        """
        Function to ensure that all the players data has been initialized in the database and then to load the Cog file
        of clan games to receive the join/leave data and then update the database eventually.
        """
        print('Clan games data reset started')
        start = time.perf_counter()
        cg_board = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        player_tags = []
        async for clan in self.bot.coc_events_imp.get_clans((n[0] for n in cg_board)):
            player_tags.extend((p.tag for p in clan.members))
        async for player in self.bot.coc_events_imp.get_players(player_tags):
            await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag)VALUES
                     ($1, $2, $3, $4, $5, $6, $7, $8) ON CONFLICT DO NOTHING""",
                                      player.name, player.tag, player.get_achievement("Games Champion").value,
                                      datetime.utcnow().strftime("%B"), 0, datetime.utcnow(), player.clan.name, player.clan.tag)
        print(f'CG data reset done {(time.perf_counter() - start)*1000}ms')
        self.bot.load_extension("cogs.games")
        print("Clan games loaded!")

    async def check_last_online(self):
        """
        Function to do a full check of clan players for the last online database..in case if bot has missed any events/
        player join and leave.
        """
        start = time.perf_counter()
        to_insert = []
        query = await self.bot.db.fetch("SELECT player_tag from last_online_data")
        print(f'Player clans check for last online data started {len([n[0] for n in query])}')
        async for player in self.bot.coc_events_imp.get_players([n[0] for n in query], update_cache=False):
            to_insert.append({''})
            if player.clan:
                await self.bot.db.execute("UPDATE last_online_data SET clan_tag=$1, clan_name=$2 WHERE player_tag=$3",
                                                      player.clan.tag, player.clan.name, player.tag)
            else:
                await self.bot.db.execute("UPDATE last_online_data SET clan_tag=$1, clan_name=$1 WHERE player_tag=$2",
                                          None, player.tag)
        query = await self.bot.db.fetch("SELECT clan_tag from clan_last_online_board WHERE channel_id IS NOT NULL")
        async for clan in self.bot.coc_events_imp.get_clans([n[0] for n in query]):
            for member in clan.members:
                await self.bot.db.execute("INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)"
                "VALUES ($1, $2, $3, $4) ON CONFLICT DO NOTHING", clan.name, clan.tag, member.name, member.tag)
        print(f'Last online members check done in {(time.perf_counter() - start) * 1000}ms')
        self.bot.reload_extension("cogs.last_online")

    @tasks.loop(minutes=40)
    async def clan_embed(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch("""SELECT clan_tag FROM clanmessage WHERE toggle IS TRUE""")
            for x in [n[0] for n in conn]:
                clan = await self.bot.coc_events.get_clan(x)
                query = await self.bot.db.fetch("SELECT requirements, channel_id, message_id from clanmessage where clan_tag=$1", x)
                message_to_update = await embed_update(clan, [n[0] for n in query][0])
                try:
                    channel = self.bot.get_channel([n[1] for n in query][0])
                    await asyncio.sleep(2)
                    message = await channel.fetch_message([n[2] for n in query][0])
                    await message.edit(embed=message_to_update)
                except (discord.Forbidden, discord.NotFound, AttributeError):
                    await self.bot.db.execute("UPDATE clanmessage SET channel_id = NULL WHERE clan_tag = $1", x)
            self.bot.clan_embed_sync = datetime.utcnow()

    @tasks.loop(minutes=30)
    async def clan_trophies(self):
        """ Function to update the clan trophy boards """
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch("""SELECT clan_tag FROM clan_trophies_board WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            clan_tags = [n[0] for n in conn]
            for x in clan_tags:
                clan = await self.bot.coc_events.get_clan(x)
                query = await self.bot.db.fetch("SELECT channel_id, message_id from clan_trophies_board where clan_tag=$1", x)
                e = ""
                i = 00
                colour = await clan_embed_colour(clan.level)
                async for player in clan.get_detailed_members():
                    i += 0o1
                    name = player.name
                    attack_win = player.attack_wins
                    defense_win = player.defense_wins
                    e += f'{i:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n'
                embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```', colour=colour,
                                      timestamp=datetime.utcnow())
                embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
                embed.set_footer(icon_url=self.bot.user.avatar_url, text="Last Updated")
                try:
                    await asyncio.sleep(2)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=embed)
                except (discord.Forbidden, discord.NotFound, AttributeError):
                    await self.bot.db.execute("UPDATE clan_trophies_board SET channel_id = NULL WHERE clan_tag = $1", x)

    @tasks.loop(minutes=60)
    async def donation_board(self):
        """Function to update the clan donation boards. I have set it up in this way that it can manage the number of entries
        according to the clan members count."""
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch(
                """SELECT clan_tag FROM clan_donation_board WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            for x in [n[0] for n in conn]:
                clan = await self.bot.coc_events.get_clan(x)
                update = await donation_board(clan)
                query = await self.bot.db.fetch("SELECT channel_id, message_id, message_id_2 from clan_donation_board where clan_tag=$1", x)
                if clan.member_count <= 30:
                    if not [n[2] for n in query][0]:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=update[0])
                        except (discord.Forbidden, discord.NotFound, AttributeError):
                            await self.bot.db.execute(
                                "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1", x)
                    else:
                        try:
                            await asyncio.sleep(2)
                            d_channel = self.bot.get_channel([n[0] for n in query][0])
                            d_message = await d_channel.fetch_message([n[2] for n in query][0])
                            await d_message.delete()
                            query_update = "UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2"
                            await self.bot.db.execute(query_update, None, x)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=update[0])
                        except (discord.Forbidden, discord.NotFound, AttributeError):
                            await self.bot.db.execute(
                                "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1", x)
                else:
                    if not [n[2] for n in query][0]:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            m2 = await channel.send(embed=update[1])
                            query_update = "UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2"
                            await self.bot.db.execute(query_update, m2.id, x)
                            await message.edit(embed=update[0])
                        except (discord.Forbidden, discord.NotFound, AttributeError):
                            await self.bot.db.execute(
                                "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1", x)
                    else:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message_1 = await channel.fetch_message([n[1] for n in query][0])
                            message_2 = await channel.fetch_message([n[2] for n in query][0])
                            await message_1.edit(embed=update[0])
                            await message_2.edit(embed=update[1])
                        except (discord.Forbidden, discord.NotFound, AttributeError):
                            await self.bot.db.execute("UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1", x)
            self.bot.clan_donation_board = datetime.utcnow()

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        home_heroes_levels = ""
        home_hero = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]
        query = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag=$1", clan.tag)
        if None in [n[0] for n in query]:
            pass
        else:
            player = await self.bot.coc_events.get_player(member.tag)
            if player.heroes:
                brk = 0
                max_level = await home_hero_max(player.town_hall)
                for hero in player.heroes:
                    if hero.name in home_hero:
                        brk += 1
                        level_m = max_level[hero.name]
                        emoji = heroes[hero.name]
                        home_heroes_levels += " {} `{}/{}` ".format(str(emoji), hero.level, level_m)
                        if brk == 3:
                            brk = 0
                            home_heroes_levels += "\n"
            else:
                home_heroes_levels = "`No Heroes`"

            lab = ""
            a = [label.name for label in player.labels]
            if not a:
                lab = "`No Labels`"
            else:
                for b in a:
                    lab += f"{labels[b]} `{b}`\n"

            try:
                embed = discord.Embed(
                    description=f"**[{player.name} - {player.tag}]({player.share_link})**\n"
                                f"<:xp:771745710739423242> `{player.exp_level}` {league[player.league.name]} `{player.trophies}`"
                                f" <:star:782926575578382386> `{player.war_stars}`"
                                f" \n\n{home_heroes_levels}\n\n"
                                f"{lab}\n**Attacks Won/Defenses Won**\n`{player.attack_wins}/{player.defense_wins}`",
                    colour=0x33cc33,
                    timestamp=datetime.utcnow())
                embed.set_thumbnail(url=town_hall_thumbnail[player.town_hall])
                embed.set_footer(text=f"Joined {clan.name}", icon_url=clan.badge.small)
                await asyncio.sleep(2)
                await self.bot.get_channel(*[n[0] for n in query]).send(embed=embed)
            except (discord.Forbidden, discord.NotFound, AttributeError):
                await self.bot.db.execute("UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1", clan.tag)

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        query = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag=$1", clan.tag)
        player = await self.bot.coc_events.get_player(member.tag)
        if None in [n[0] for n in query]:
            pass
        else:
            room_id = [n[0] for n in query]
            pos = {"Leader": "<:leader:787700344788484104>",
                   "Co-Leader": "<:co:787700369156210688>",
                   "Elder": "<:elder:787700394415095860>",
                   "Member": "<:member:787700421493391390>"
                   }
            try:
                embed = discord.Embed(
                    description=f"**[{member.name} - {member.tag}]({member.share_link})**\n"
                                f"{town_hall_emojis[player.town_hall]} {league[member.league.name]} `{member.trophies}`"
                                f"{pos[str(member.role)]} {str(member.role)} <:donations:787725299721961472> "
                                f"<:donated:787717758762745916> {member.donations} | {member.received} <:received:787717758959091763>",
                    colour=0xd52929,
                    timestamp=datetime.utcnow())
                embed.set_footer(text=f"Left {clan.name}", icon_url=clan.badge.small)
                await asyncio.sleep(2)
                await self.bot.get_channel(*room_id).send(embed=embed)
            except (discord.Forbidden, discord.NotFound, AttributeError):
                await self.bot.db.execute("UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1", clan.tag)

    async def safe_send(self, channel_id, content=None, embed=None):
        if content and len(content) > 2000:
            log.info(f"{channel_id} content {content} is too long; didn't try to send")
            return
        try:
            log.debug(f'sending message to {channel_id}')
            return await self.bot.http.send_message(channel_id, content, embed=embed and embed.to_dict())
        except (discord.Forbidden, discord.NotFound):
            await self.bot.db.execute("UPDATE clan_donation_logs SET toggle = False WHERE channel_id = $1", channel_id)
            return
        except:
            log.exception(f"{channel_id} failed to send {content} {embed}")

    @coc.ClientEvents.clan_loop_finish()
    async def dispatch_callbacks(self, *args, **kwargs):
        try:
            s = time.perf_counter()
            await self.send_donation_log_events()
        except:
            log.exception('sending donation log events')
        else:
            log.info('ran donation log events, at perf: %sms', (time.perf_counter() - s) * 1000)

    async def send_donation_log_events(self):
        query = """SELECT channel_id, 
                          clan_tag,
                                  guild_id, 
                                  "interval", 
                                  toggle,
                                  type,
                                  detailed 
                           FROM clan_donation_logs  
                           WHERE clan_tag = ANY($1::TEXT[]) 
                           AND clan_donation_logs.toggle = TRUE
                           AND clan_donation_logs.type = 'donation'
                        """
        query2 = """SELECT channel_id, 
                                  clan_tag,
                                  guild_id, 
                                  "interval", 
                                  toggle,
                                  type,
                                  detailed  
                            FROM clan_donation_logs
                            INNER JOIN players_test
                            ON players_test.fake_clan_tag = clan_donation_logs.clan_tag
                            WHERE player_tag = ANY($1::TEXT[])
                            AND clan_donation_logs.toggle = True
                            AND clan_donation_logs.type = 'donation'
                        """

        clan_tags = list(set(n['clan_tag'] for n in self.donation_log_batch_data))
        player_tags = list(set(p['player_tag'] for p in self.donation_log_batch_data))

        log.debug(f"clan tags: {clan_tags}")
        fetch = await self.bot.db.fetch(query, clan_tags)
        fetch2 = await self.bot.db.fetch(query2, player_tags)
        clan_tag_to_channel_data = {}
        for row in itertools.chain(fetch, fetch2):
            try:
                clan_tag_to_channel_data[row['clan_tag']].append(LogConfig(bot=None, record=row))
            except KeyError:
                clan_tag_to_channel_data[row['clan_tag']] = [LogConfig(bot=None, record=row)]

        query = """SELECT DISTINCT player_tag, fake_clan_tag FROM players_test WHERE fake_clan_tag is not null AND player_tag = ANY($1::TEXT[])"""
        fetch = await self.bot.db.fetch(query, player_tags)
        fake_clan_players = {row['player_tag']: row['fake_clan_tag'] for row in fetch}

        events = []
        data = copy.copy(self.donation_log_batch_data)
        self.donation_log_batch_data.clear()
        for event in data:
            for log_config in clan_tag_to_channel_data.get(event['clan_tag'], []):
                events.append(
                    SlimDonationEvent2(
                        event['donations'],
                        event['received'],
                        event['player_name'],
                        event['player_tag'],
                        event['clan_tag'],
                        event['clan_name'],
                        log_config
                    )
                )
            try:
                fake_clan_tag = fake_clan_players[event['player_tag']]
            except KeyError:
                pass
            else:
                for log_config in clan_tag_to_channel_data.get(fake_clan_tag, []):
                    events.append(
                        SlimDonationEvent2(
                            event['donations'],
                            event['received'],
                            event['player_name'],
                            event['player_tag'],
                            event['clan_tag'],
                            event['clan_name'],
                            log_config
                        )
                    )

        events.sort(key=lambda n: n.log_config.channel_id)

        for config, events in itertools.groupby(events, key=lambda n: n.log_config):
            events = list(events)
            channel_id = config.channel_id
            log.debug(f"running {channel_id}")
            if config.detailed:
                embeds = await get_detailed_log(self.bot.coc_donation, events)
                for x in embeds:
                    log.debug(f'Dispatching a log to channel (ID {channel_id}), {x}')
                    await self.safe_send(channel_id, embed=x)

    @coc.ClanEvents.member_donations()
    async def on_clan_member_donation(self, old_player: CustomClanMember, player: CustomClanMember):
        log.debug(f'Received on_clan_member_donation event for player {player} of clan {player.clan}')
        if old_player.donations > player.donations:
            donations = player.donations
        else:
            donations = player.donations - old_player.donations

        async with self.donation_log_batch_lock:
            self.donation_log_batch_data.append({
                'player_tag': player.tag,
                'player_name': player.name,
                'clan_tag': player.clan and player.clan.tag,
                'clan_name': player.clan and player.clan.name,
                'donations': donations,
                'received': 0,
                'time': datetime.utcnow().isoformat(),
            })

    @coc.ClanEvents.member_received()
    async def on_clan_member_received(self, old_player, player):
        old_received = old_player.received
        new_received = player.received
        log.debug(f'Received on_clan_member_received event for player {player} of clan {player.clan}')
        if old_received > new_received:
            received = new_received
        else:
            received = new_received - old_received

        async with self.donation_log_batch_lock:
            self.donation_log_batch_data.append({
                'player_tag': player.tag,
                'player_name': player.name,
                'clan_tag': player.clan and player.clan.tag,
                'clan_name': player.clan and player.clan.name,
                'donations': 0,
                'received': received,
                'time': datetime.utcnow().isoformat(),
            })


def setup(bot):
    bot.add_cog(Background_Management(bot))