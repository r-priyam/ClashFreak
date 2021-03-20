import logging
import asyncio
import datetime
import discord
import time
import copy
from cogs.utils.donation_log_helper import SlimDonationEvent2, get_detailed_log
import itertools
import coc
from datetime import timedelta
from discord.ext import commands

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


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.coc_events_imp.add_clan_updates(*["#9QCP0LLR", "#8UQC2RVY", "#LVLY9CCY"])
        # self.bot.coc_events_imp.add_clan_updates(*["#YRPJ280Y", "#PYPC00JC"])
        listeners = (
            self.on_clan_member_donation,
            self.on_clan_member_received,
            self.dispatch_callbacks,
        )
        self.bot.coc_events_imp.add_events(*listeners)
        loop = asyncio.get_event_loop()
        self.donation_log_batch_lock = asyncio.Lock(loop=loop)
        self.donation_log_batch_data = []

    async def safe_send(self, channel_id, content=None, embed=None):
        if content and len(content) > 2000:
            log.info(f"{channel_id} content {content} is too long; didn't try to send")
            return
        try:
            log.debug(f'sending message to {channel_id}')
            return await self.bot.http.send_message(channel_id, content, embed=embed and embed.to_dict())
        except (discord.Forbidden, discord.NotFound):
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
                embeds = await get_detailed_log(self.bot.coc_events_imp, events)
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
                'time': datetime.datetime.utcnow().isoformat(),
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
                'time': datetime.datetime.utcnow().isoformat(),
            })


def setup(bot):
    bot.add_cog(experiment(bot))
