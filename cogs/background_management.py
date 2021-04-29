import asyncio
import copy
import itertools
import logging
import time
from datetime import datetime, timedelta

import coc
import discord
from discord.ext import tasks, commands

from cogs.utils.colours import clan_embed_colour
from cogs.utils.donation_log_helper import SlimDonationEvent2, get_detailed_log
from cogs.utils.emojis import league, heroes, town_hall_emojis, labels, town_hall_thumbnail
from cogs.utils.player_helper import home_hero_max

log = logging.getLogger(__name__)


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


class BackgroundManagement(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tags_updater.start()
        self.clan_trophies.start()
        self.bot.coc_events.add_events(self.on_clan_member_join)
        self.bot.coc_events.add_events(self.on_clan_member_leave)

        listeners = (
            self.on_clan_member_donation,
            self.on_clan_member_received,
            self.dispatch_callbacks,
            self.on_clan_member_leave_donation
        )
        self.bot.coc_donation.add_events(*listeners)

        self.donation_log_batch_data = []
        self.donation_log_batch_lock = asyncio.Lock(loop=bot.loop)

        self.donation_data_batch = []
        self.donation_data_batch_lock = asyncio.Lock(loop=bot.loop)

        self.insert_donation_clan_data.start()

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_clan_member_join,
                                          self.on_clan_member_leave)
        listeners = (
            self.on_clan_member_donation,
            self.on_clan_member_received,
            self.dispatch_callbacks,
            self.on_clan_member_leave_donation
        )
        self.bot.coc_donation.add_events(*listeners)

    @tasks.loop(seconds=1.0)
    async def tags_updater(self):
        await self.bot.wait_until_ready()
        self.bot.coc_events.add_clan_updates(*self.bot.clan_member_logs_tags)
        self.bot.coc_last_online.add_clan_updates(*self.bot.last_online_tags)
        self.bot.coc_donation.add_clan_updates(*self.bot.clan_donation_tags, *self.bot.donation_board_tags)

    # async def test(self):
    #     query = "SELECT DISTINCT player_tag FROM last_online_data"
    #     fetch = await self.bot.db.fetch(query)
    #
    #     query = """UPDATE last_online_data
    #                               SET donations   = x.fin + x.sic
    #                               FROM (SELECT x.player_tag, x.fin, x.sic
    #                               FROM jsonb_to_recordset($1::jsonb)
    #                               AS x (player_tag TEXT, fin INTEGER, sic INTEGER))
    #                               AS x WHERE last_online_data.player_tag = x.player_tag
    #                                            """
    #     to_insert = []
    #     print(f'Starting loop for player updates. {len(fetch)} players to update!')
    #     start = time.perf_counter()
    #     async for player in self.bot.coc.get_players((n[0] for n in fetch), update_cache=False):
    #         to_insert.append({
    #             'player_tag': player.tag,
    #             'fin': player.get_achievement('Friend in Need').value,
    #             'sic': player.get_achievement('Sharing is caring').value
    #         })
    #         await asyncio.sleep(0.01)
    #     await self.bot.db.execute(query, to_insert)
    #     print(f'Loop for event updates finished. Took {(time.perf_counter() - start) * 1000}ms')

    @tasks.loop(minutes=30)
    async def clan_trophies(self):
        """ Function to update the clan trophy boards """
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch(
                """SELECT clan_tag FROM clan_trophies_board WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            clan_tags = [n[0] for n in conn]
            for x in clan_tags:
                clan = await self.bot.coc_events.get_clan(x)
                query = await self.bot.db.fetch(
                    "SELECT channel_id, message_id from clan_trophies_board where clan_tag=$1", x)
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

    async def safe_send_member_logs(self, channel_id, embed=None):
        try:
            log.debug(f'sending message to {channel_id}')
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
            await channel.send(embed=embed)
        except (discord.Forbidden, discord.NotFound):
            await self.bot.db.execute("UPDATE clan_member_log SET channel_id = NULL WHERE channel_id = $1", channel_id)
            return
        except Exception as e:
            log.exception(f"{channel_id} failed to send {embed} {e}")

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        home_heroes_levels = ""
        home_hero = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]

        query = """SELECT channel_id FROM clan_member_log WHERE clan_tag = $1"""
        fetch = await self.bot.db.fetch(query, clan.tag)
        if None in [n[0] for n in fetch]:
            return
        log_channel_id = [n[0] for n in fetch]
        player = await self.bot.coc_events.get_player(member.tag)
        if player.heroes:
            line_break = 0
            max_level = await home_hero_max(player.town_hall)
            for hero in player.heroes:
                if hero.name in home_hero:
                    line_break += 1
                    home_heroes_levels += f"{heroes[hero.name]} `{hero.level}/{max_level[hero.name]}`"
                    if line_break == 3:
                        line_break = 0
                        home_heroes_levels += "\n"
        else:
            home_heroes_levels = "**No Heroes**"

        player_labels = ""
        raw_labels = [label.name for label in player.labels]
        if not raw_labels:
            player_labels = "**No Labels**"
        else:
            for label_name in raw_labels:
                player_labels += f"{labels[label_name]} `{label_name}`\n"

        embed = discord.Embed(description=f"**[{player.name} - {player.tag}]({player.share_link})**\n"
                                          f"<:xp:771745710739423242> `{player.exp_level}` {league[player.league.name]} `{player.trophies}`"
                                          f" <:star:782926575578382386> `{player.war_stars}`\n\n{home_heroes_levels}\n\n"
                                          f"{player_labels}\n**Attacks Won/Defenses Won**\n`{player.attack_wins}/{player.defense_wins}`",
                              colour=0x33cc33, timestamp=datetime.utcnow())
        embed.set_thumbnail(url=town_hall_thumbnail[player.town_hall])
        embed.set_footer(text=f"Joined {clan.name}", icon_url=clan.badge.small)
        await self.safe_send_member_logs(log_channel_id[0], embed)

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        query = """SELECT channel_id FROM clan_member_log WHERE clan_tag = $1"""
        fetch = await self.bot.db.fetch(query, clan.tag)
        if None in [n[0] for n in fetch]:
            return

        log_channel = [n[0] for n in fetch]
        player = await self.bot.coc_events.get_player(member.tag)
        pos = {"Leader": "<:leader:787700344788484104>",
               "Co-Leader": "<:co:787700369156210688>",
               "Elder": "<:elder:787700394415095860>",
               "Member": "<:member:787700421493391390>"
               }
        embed = discord.Embed(description=f"**[{member.name} - {member.tag}]({member.share_link})**\n"
                                          f"{town_hall_emojis[player.town_hall]} {league[member.league.name]} `{member.trophies}`"
                                          f"{pos[str(member.role)]} {str(member.role)} <:donations:787725299721961472> "
                                          f"<:donated:787717758762745916> {member.donations} | {member.received} <:received:787717758959091763>",
                              colour=0xd52929, timestamp=datetime.utcnow())
        embed.set_footer(text=f"Left {clan.name}", icon_url=clan.badge.small)
        await self.safe_send_member_logs(log_channel[0], embed)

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
        except Exception as e:
            log.exception(f"{channel_id} failed to send {content} {embed} {e}")

    @coc.ClientEvents.clan_loop_finish()
    async def dispatch_callbacks(self, *args, **kwargs):
        try:
            s = time.perf_counter()
            await self.send_donation_log_events()
        except Exception as e:
            log.exception(f'sending donation log events {e}')
        else:
            log.debug('ran donation log events, at perf: %sms', (time.perf_counter() - s) * 1000)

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

    async def insert_donation_data_data(self):
        query = """INSERT INTO donation_records (clan_tag, player_tag, donations, receives) SELECT x.clan_tag, x.player_tag,
                   x.donations, x.receives FROM jsonb_to_recordset($1::jsonb) AS x(clan_tag TEXT, player_tag TEXT, 
                   donations BIGINT, receives BIGINT)"""

        if self.donation_data_batch:
            await self.bot.db.execute(query, self.donation_data_batch)
            self.donation_data_batch.clear()

    @tasks.loop(seconds=10.0)
    async def insert_donation_clan_data(self):
        async with self.donation_data_batch_lock:
            await self.insert_donation_data_data()

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave_donation(self, member, clan):
        print(member.name, clan.tag)
        async with self.donation_data_batch_lock:
            self.donation_data_batch.append({'clan_tag': clan.tag,
                                             'player_tag': member.tag,
                                             'donations': int(member.donations),
                                             'receives': int(member.received)})


def setup(bot):
    bot.add_cog(BackgroundManagement(bot))
