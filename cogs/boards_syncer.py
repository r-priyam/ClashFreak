import asyncio
import logging
from datetime import datetime

import coc
import discord
import pytz
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands
from discord.ext import tasks

from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import embed_update, donation_board, super_troops_board
from cogs.utils.time_danny import human_timedelta
from cogs.utils.war_events_helper import war_message
from cogs.war_events import WarEvents

log = logging.getLogger(__name__)
DEFAULT_SLEEP = 1.0


class Details:
    __slots__ = ('bot', 'clan', 'clan_tag', 'channel_id', 'message_id', 'message_two', 'content', 'missed_message')

    def __init__(self, bot, **kwargs) -> None:
        self.bot = bot
        data = kwargs.get
        self.clan = data('clan')
        self.clan_tag = data('clan_tag')
        self.channel_id = data('channel_id')
        self.message_id = data('message_id')
        self.message_two = data('message_two')
        self.content = data('content')
        self.missed_message = data('missed_message')

    @property
    def channel(self) -> discord.TextChannel:
        return self.bot.get_channel(self.channel_id)


class BoardsSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.clan_games = False
        self.check_clan_games_time.start()
        self.bot.scheduler.add_job(self.clan_embed_update, CronTrigger(minute='59'))
        self.bot.scheduler.add_job(self.donation_board_update, CronTrigger(minute='59'))
        self.bot.scheduler.add_job(self.last_online_board_update, CronTrigger(minute='59, 30'))
        self.bot.scheduler.add_job(self.clan_games_board_update, CronTrigger(minute='59, 30'))
        self.bot.scheduler.add_job(self.war_message_update, CronTrigger(minute='59, 30'))
        self.bot.scheduler.add_job(self.super_troops_board_update,
                                   CronTrigger(hour='1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23'))

    def cog_unload(self):
        scheduler_tasks = [self.clan_embed_update, self.donation_board_update, self.last_online_board_update,
                           self.clan_games_board_update, self.war_message_update, self.super_troops_board_update]
        self.bot.scheduler.remove_job(*scheduler_tasks)

    @tasks.loop(seconds=5.0)
    async def check_clan_games_time(self):
        current_date = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%d")
        current_time = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%H:%M")
        if '22' <= current_date <= '28':
            if current_date == '22' and current_time > '11:42':
                self.bot.clan_games = True
            elif current_date in ['23', '24', '25', '26', '27', '28']:
                self.bot.clan_games = True
            elif current_date == '28' and current_time > '14:59':
                self.bot.clan_games = False

    async def safe_update_embed(self, details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_embed SET toggle = FALSE WHERE clan_tag = $1"

        if details.channel is None:
            await self.bot.db.execute(query, details.clan_tag)
            return
        try:
            message = await details.channel.fetch_message(details.message_id)
            await message.edit(embed=details.content)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, details.clan_tag)
            return

    async def clan_embed_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id, requirements FROM clan_embed WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        embed_data = {n['clan_tag']: {'channel': n['channel_id'], 'message': n['message_id'],
                                      'requirements': n['requirements']} for n in fetch}

        if embed_data:
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                message = await embed_update(clan, embed_data[clan.tag].get('requirements'))
                await self.safe_update_embed(Details(bot=self.bot, clan_tag=clan.tag,
                                                     channel_id=embed_data[clan.tag].get('channel'),
                                                     message_id=embed_data[clan.tag].get('message'),
                                                     content=message))

    async def safe_edit_donation_board(self, details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"

        if details.channel is None and details.clan is not None:
            await self.bot.db.execute(query, details.clan.tag)
            return
        if details.clan and details.content:
            if details.clan.member_count <= 30:
                try:
                    message = await details.channel.fetch_message(details.message_id)
                    await message.edit(embed=details.content[0])
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, details.clan.tag)
                    return
                if details.message_two:
                    try:
                        message = await details.channel.fetch_message(details.message_two)
                        await message.delete()
                        query_delete = "UPDATE clan_donation_board SET message_id_2 = NULL WHERE clan_tag = $1"
                        await self.bot.db.execute(query_delete, details.clan.tag)
                    except(discord.Forbidden, discord.NotFound):
                        await self.bot.db.execute(query, details.clan.tag)
                        return
            else:
                if not details.message_two:
                    try:
                        message = await details.channel.fetch_message(details.message_id)
                        await message.edit(embed=details.content[0])
                        message_two = await details.channel.send(embed=details.content[1])
                        query_message_two = "UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2"
                        await self.bot.db.execute(query_message_two, message_two.id, details.clan.tag)
                    except(discord.Forbidden, discord.NotFound):
                        await self.bot.db.execute(query, details.clan.tag)
                        return
                else:
                    
                    try:
                        message = await details.channel.fetch_message(details.message_id)
                        message_2 = await details.channel.fetch_message(details.message_two)
                        await message.edit(embed=details.content[0])
                        await message_2.edit(embed=details.content[1])
                    except(discord.Forbidden, discord.NotFound):
                        await self.bot.db.execute(query, details.clan.tag)
                        return

    async def donation_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id, message_id_2 FROM clan_donation_board WHERE
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {n['clan_tag']: {'channel': n['channel_id'], 'message_one': n['message_id'],
                                'message_two': n['message_id_2']} for n in fetch}
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            message_update = await donation_board(self, clan)
            try:
                await self.safe_edit_donation_board(Details(self.bot, clan=clan,
                                                            channel_id=data[clan.tag].get('channel'),
                                                            message_id=data[clan.tag].get('message_one'),
                                                            message_two=data[clan.tag].get('message_two'),
                                                            content=message_update))
            except KeyError:
                continue

    async def safe_edit_last_online_board(self, details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"

        if details.channel is None:
            await self.bot.db.execute(query, details.clan_tag)
            return

        try:
            message = await details.channel.fetch_message(details.message_id)
            await message.edit(embed=details.content)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, details.clan_tag)
            return

    async def last_online_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id FROM clan_last_online_board WHERE channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)

        data = {n['clan_tag']: {'channel': n['channel_id'], 'message': n['message_id']} for n in fetch}
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            colour = await clan_embed_colour(clan.level)
            query = """SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 ORDER BY last_updated
                       DESC NULLS LAST"""
            fetch_data = await self.bot.db.fetch(query, clan.tag)

            last_online_data = ""
            last_online = [(n['last_updated'], n['player_name']) for n in fetch_data]
            for details in last_online:
                converted_time = f'{human_timedelta(details[0], accuracy=2, brief=True, suffix=False)}' \
                    if details[0] is not None else str(None)
                last_online_data += f'{converted_time:<13}{details[1]}\n'
            embed = discord.Embed(description=f"```Last Online  In Game Name\n{last_online_data}```",
                                  colour=colour, timestamp=datetime.utcnow())
            embed.set_footer(text='Last updated', icon_url=self.bot.user.avatar_url)
            embed.set_author(name=clan.name, icon_url=clan.badge.url)
            # noinspection PyTypeChecker
            try:
                await self.safe_edit_last_online_board(Details(self.bot, clan_tag=clan.tag,
                                                               channel_id=data[clan.tag].get('channel'),
                                                               message_id=data[clan.tag].get('message'),
                                                               content=embed))
            except KeyError:
                continue

    async def safe_edit_clan_games_board(self, details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        query = """UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"""

        if details.channel is None:
            await self.bot.db.execute(query, details.clan_tag)
            return

        try:
            message = await details.channel.fetch_message(details.message_id)
            await message.edit(embed=details.content)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, details.clan_tag)
            return

    async def clan_games_board_update(self):
        if self.bot.clan_games:
            if self.bot.maintenance:
                return

            query = "SELECT clan_tag, channel_id, message_id from clan_cg_board WHERE message_id IS NOT NULL"
            fetch = await self.bot.db.fetch(query)

            data = {n['clan_tag']: {'channel': n['channel_id'], 'message': n['message_id']} for n in fetch}
            async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
                query = """SELECT player_name, new_points FROM clan_games_points WHERE clan_tag = $1 ORDER BY new_points
                        DESC"""
                data_to_fetch = await self.bot.db.fetch(query, clan.tag)
                games_data = [(n['player_name'], n['new_points']) for n in data_to_fetch]

                final_points = ""
                point = 0
                for idx, details in enumerate(games_data):
                    details = list(details)
                    if details[1] > 4000:
                        details[1] = 4000
                    final_points += f'{idx + 1:<3}{details[1]:>5}  {details[0]}\n'
                    point += details[1]
                embed = discord.Embed(colour=0x7289da, timestamp=datetime.utcnow())
                embed.set_author(name=clan.name, icon_url=clan.badge.url)
                embed.description = f"**Clan Games Scoreboard {datetime.now().strftime('%B %Y')}**\n" \
                                    f"```# Points  In Game Name\n{final_points}```"
                embed.set_footer(text=f'Total Points - {point}')
                # noinspection PyTypeChecker
                try:
                    await self.safe_edit_clan_games_board(Details(self.bot, clan_tag=clan.tag,
                                                                  channel_id=data[clan.tag].get('channel'),
                                                                  message_id=data[clan.tag].get('message'),
                                                                  content=embed))
                except KeyError:
                    continue

    @staticmethod
    async def safe_edit_war_message(details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        if details.channel is None:
            return

        try:
            message = await details.channel.fetch_message(details.message_id)
            await message.edit(embed=details.content)
        except discord.HTTPException:
            return

        if details.missed_message is not None:
            try:
                await details.channel.send(embed=details.missed_message[0])
                await details.channel.send(embed=details.missed_message[1])
            except (discord.HTTPException, IndexError):
                return

    async def war_message_update(self):
        query = """SELECT clan_tag, channel_id, message_id, missed_message FROM clan_war_feed WHERE update IS TRUE AND
                   channel_id IS NOT NULL"""
        fetch = await self.bot.db.fetch(query)
        if fetch:
            clan_details = {n['clan_tag']: {'channel': n['channel_id'], 'message': n['message_id'],
                                            'missed': n['missed_message']} for n in fetch}
            for clan_tag, details in clan_details.items():
                channel_id = details.get('channel')
                message_id = details.get('message')
                missed = details.get('missed_message')

                try:
                    war = await self.bot.coc_war.get_clan_war(clan_tag)
                except(coc.PrivateWarLog, coc.GatewayError, coc.Maintenance):
                    continue

                if war.clan.tag is not None:
                    message = await war_message(war)
                    if war.state == "inWar":
                        await self.safe_edit_war_message(
                            Details(self.bot, channel_id=channel_id, message_id=message_id, content=message))
                    elif war.state == "warEnded":
                        message = await war_message(war)
                        if missed is False:
                            missed_message = await WarEvents.attacks_message(war)
                            await self.safe_edit_war_message(Details(self.bot, channel_id=channel_id,
                                                                     message_id=message_id, content=message,
                                                                     missed_message=missed_message))
                        else:
                            await self.safe_edit_war_message(Details(self.bot, channel_id=channel_id,
                                                                     message_id=message_id, content=message))
                            to_update = """UPDATE clan_war_feed SET update = NULL, missed_message = TRUE WHERE
                                           clan_tag = $1"""
                            await self.bot.db.execute(to_update, war.clan.tag)

    async def safe_edit_super_troops_board(self, details: Details) -> None:
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_super_troops_board SET toggle = False WHERE clan_tag = $1"

        if details.channel is None:
            await self.bot.db.execute(query, details.clan_tag)
            return

        try:
            message = await details.channel.fetch_message(details.message_id)
            await message.edit(embed=details.content)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, details.clan_tag)
            return

    async def super_troops_board_update(self):
        if self.bot.maintenance:
            return

        query = """SELECT clan_tag, channel_id, message_id FROM clan_super_troops_board WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        data = {n['clan_tag']: {'channel': n['channel_id'], 'message': n['message_id']} for n in fetch}
        async for clan in self.bot.coc_events.get_clans((n[0] for n in fetch), update_cache=False, cache=False):
            message_update = await super_troops_board(clan)
            try:
                await self.safe_edit_super_troops_board(Details(self.bot, clan_tag=clan.tag,
                                                                channel_id=data[clan.tag].get('channel'),
                                                                message_id=data[clan.tag].get('message'),
                                                                content=message_update))
            except KeyError:
                continue


def setup(bot):
    bot.add_cog(BoardsSyncer(bot))
