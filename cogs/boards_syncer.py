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
DEFAULT_SLEEP = 2.5


class BoardsSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.clan_games = False
        self.check_clan_games_time.start()
        self.bot.scheduler.add_job(self.clan_embed_update,
                                   CronTrigger(minute='59', timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.donation_board_update,
                                   CronTrigger(minute='59', timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.last_online_board_update,
                                   CronTrigger(minute='59, 30', timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.clan_games_board_update,
                                   CronTrigger(minute='59, 30', timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.war_message_update,
                                   CronTrigger(minute='59, 30', timezone=pytz.timezone('Asia/Kolkata')))
        self.bot.scheduler.add_job(self.super_troops_board_update,
                                   CronTrigger(hour='1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23',
                                               timezone=pytz.timezone('Asia/Kolkata')))

    def cog_unload(self):
        self.bot.scheduler.remove_job(self.clan_embed_update)
        self.bot.scheduler.remove_job(self.donation_board_update)
        self.bot.scheduler.remove_job(self.last_online_board_update)
        self.bot.scheduler.remove_job(self.clan_games_board_update)
        self.bot.scheduler.remove_job(self.war_message_update)
        self.bot.scheduler.remove_job(self.super_troops_board_update)

    async def safe_update_embed(self, clan_tag, channel_id, message_id, embed):
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clanmessage SET toggle = FALSE WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan_tag)
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=embed)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, clan_tag)
            return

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

    async def clan_embed_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance:
            return
        query = "SELECT clan_tag FROM clanmessage WHERE toggle IS TRUE"
        fetch = await self.bot.db.fetch(query)
        for clan_tag in [n[0] for n in fetch]:
            clan = await self.bot.coc_events.get_clan(clan_tag)
            query = "SELECT requirements, channel_id, message_id FROM clanmessage WHERE clan_tag = $1"
            fetch = await self.bot.db.fetch(query, clan_tag)
            message = await embed_update(clan, [n[0] for n in fetch][0])
            await self.safe_update_embed(clan_tag, [n[1] for n in fetch][0], [n[2] for n in fetch][0], message)
        self.bot.clan_embed_sync = datetime.utcnow()

    async def safe_edit_donation_board(self, clan, embed, channel_id, message_one, message_two=None):
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan.tag)
            return
        if clan.member_count <= 30:
            try:
                message = await channel.fetch_message(message_one)
                await message.edit(embed=embed[0])
            except(discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, clan.tag)
                return
            if message_two:
                try:
                    message = await channel.fetch_message(message_two)
                    await message.delete()
                    await self.bot.db.execute("UPDATE clan_donation_board SET message_id_2 = NULL WHERE clan_tag = $1",
                                              clan.tag)
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return
        else:
            if not message_two:
                try:
                    message = await channel.fetch_message(message_one)
                    await message.edit(embed=embed[0])
                    message_t = await channel.send(embed=embed[1])
                    await self.bot.db.execute("UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2",
                                              message_t.id, clan.tag)
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return
            else:
                try:
                    message = await channel.fetch_message(message_one)
                    message_2 = await channel.fetch_message(message_two)
                    await message.edit(embed=embed[0])
                    await message_2.edit(embed=embed[1])
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return

    async def donation_board_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance:
            return
        query = "SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL"
        fetch = await self.bot.db.fetch(query)
        for clan_tag in [n[0] for n in fetch]:
            clan = await self.bot.coc_events.get_clan(clan_tag)
            updated_message = await donation_board(self, clan)
            query = "SELECT channel_id, message_id, message_id_2 from clan_donation_board where clan_tag = $1"
            fetch = await self.bot.db.fetch(query, clan.tag)
            await self.safe_edit_donation_board(clan, updated_message, [n[0] for n in fetch][0],
                                                [n[1] for n in fetch][0], [n[2] for n in fetch][0])
        self.bot.clan_donation_board = datetime.utcnow()

    async def safe_edit_last_online_board(self, clan_tag, channel_id, message_id, data):
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan_tag)
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=data)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, clan_tag)
            return

    async def last_online_board_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance:
            return
        for clan_tag in self.bot.last_online_tags:
            clan = await self.bot.coc_last_online.get_clan(clan_tag)
            colour = await clan_embed_colour(clan.level)
            data_available = ""
            data_not_available = ""
            query = "SELECT channel_id, message_id FROM clan_last_online_board WHERE clan_tag = $1"
            channel_details = await self.bot.db.fetch(query, clan_tag)
            query = "SELECT player_name, last_updated, player_tag FROM last_online_data WHERE clan_tag=$1 AND " \
                    "last_updated IS NOT NULL"
            fetch_data = await self.bot.db.fetch(query, clan_tag)

            data = {[n[2] for n in fetch_data][i]: {"name": [n[0] for n in fetch_data][i],
                                                    "updated": [n[1] for n in fetch_data][i]}
                    for i in range(len([n[0] for n in fetch_data]))}
            try:
                sorted_last_online = sorted(data.items(), key=lambda i: i[1]["updated"], reverse=True)
                sorted_data = {k: v for k, v in sorted_last_online}
            except TypeError:
                sorted_last_online = data.items()
                sorted_data = {k: v for k, v in sorted_last_online}

            for idx, (i, j) in enumerate(sorted_data.items()):
                time_data = f"{human_timedelta(j['updated'], accuracy=2, brief=True, suffix=False)}"
                data_available += f"{idx + 1:<3} {time_data:<11} {j['name']}\n"

            query = "SELECT player_name, last_updated, player_tag FROM last_online_data WHERE clan_tag = $1 AND " \
                    "last_updated IS NULL"
            fetch = await self.bot.db.fetch(query, clan_tag)

            data_two = {[n[2] for n in fetch][i]: {"name": [n[0] for n in fetch][i],
                                                   "online": [n[1] for n in fetch][i]} for i in
                        range(len([n[0] for n in fetch]))}

            for idx, (i, j) in enumerate(data_two.items()):
                data_not_available += f"{idx + 1:<3} {j['name']}\n"

            if not fetch:
                e = discord.Embed(description=f"```#  Last Online  In Game Name\n{data_available}```", colour=colour,
                                  timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=self.bot.user.avatar_url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            elif not fetch_data:
                e = discord.Embed(description=f"```No Activity recorded yet -\n{data_not_available}```", colour=colour,
                                  timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=self.bot.user.avatar_url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            else:
                e = discord.Embed(
                    description=f"```#  Last Online  In Game Name\n{data_available}\n"
                                f"No Activity recorded yet -\n{data_not_available}```",
                    colour=colour, timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=self.bot.user.avatar_url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            await self.safe_edit_last_online_board(clan_tag, [n[0] for n in channel_details][0],
                                                   [n[1] for n in channel_details][0], e)
        self.bot.last_online_sync = datetime.utcnow()

    async def safe_edit_clan_games_board(self, clan_tag, channel_id, message_id, data):
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan_tag)
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=data)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, clan_tag)
            return

    async def clan_games_board_update(self):
        await self.bot.wait_until_ready()
        if self.bot.clan_games:
            if self.bot.maintenance:
                return
            query = "SELECT clan_tag from clan_cg_board WHERE message_id IS NOT NULL"
            fetch = await self.bot.db.fetch(query)
            for clan_tag in [n[0] for n in fetch]:
                query = "SELECT channel_id, message_id FROM clan_cg_board WHERE clan_tag = $1"
                fetch = await self.bot.db.fetch(query, clan_tag)
                query = "SELECT player_name, player_tag, new_points FROM clan_games_points WHERE clan_tag = $1"
                data_to_fetch = await self.bot.db.fetch(query, clan_tag)
                names = {n["player_tag"]: {'name': n["player_name"], 'point': n["new_points"]} for n in data_to_fetch}
                sorted_tuples = sorted(names.items(), key=lambda item: item[1]["point"], reverse=True)
                sorted_dict = {k: v for k, v in sorted_tuples}

                final_points = ""
                point = 0
                for idx, (i, j) in enumerate(sorted_dict.items()):
                    if j["point"] > 4000:
                        j["point"] = 4000
                    final_points += f'{idx + 1:<3}{j["point"]:>5}  {j["name"]}\n'
                    point += j['point']
                clan = await self.bot.coc_events_imp.get_clan(clan_tag)
                e = discord.Embed(colour=0x7289da, timestamp=datetime.utcnow())
                e.set_author(name=clan.name, icon_url=clan.badge.url)
                if len(final_points) == 0:
                    e.description = f'No one started yet'
                else:
                    e.description = f"**Clan Games Scoreboard {datetime.now().strftime('%B %Y')}**\n" \
                                    f"```# Points  In Game Name\n{final_points}```"
                    e.set_footer(text=f'Total Points - {point}')
                await self.safe_edit_clan_games_board(clan_tag, *[n[0] for n in fetch], *[n[1] for n in fetch], e)

    async def safe_edit_war_message(self, channel_id, message_id, data, missed_message=None):
        await asyncio.sleep(DEFAULT_SLEEP)
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=data)
        except discord.HTTPException:
            return
        if missed_message is not None:
            try:
                await channel.send(embed=missed_message[0])
                await channel.send(embed=missed_message[1])
            except (discord.HTTPException, IndexError):
                return

    async def war_message_update(self):
        await self.bot.wait_until_ready()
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
                    war = None

                if war.clan.tag is not None or war is not None:
                    message = await war_message(war)
                    if war.state == "inWar":
                        await self.safe_edit_war_message(channel_id, message_id, message)
                    elif war.state == "warEnded":
                        message = await war_message(war)
                        if missed is False:
                            missed_message = await WarEvents.attacks_message(war)
                            await self.safe_edit_war_message(channel_id, message_id, message, missed_message)
                        else:
                            await self.safe_edit_war_message(channel_id, message_id, message)
                            to_update = """UPDATE clan_war_feed SET update = NULL, missed_message = TRUE WHERE 
                                           clan_tag = $1"""
                            await self.bot.db.execute(to_update, war.clan.tag)
        self.bot.war_feed_sync = datetime.utcnow()

    async def safe_edit_super_troops_board(self, clan_tag, channel_id, message_id, data):
        await asyncio.sleep(DEFAULT_SLEEP)
        query = "UPDATE clan_super_troops_board SET channel_id = NULL WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan_tag)
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=data)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, clan_tag)
            return

    async def super_troops_board_update(self):
        if self.bot.maintenance:
            return
        query = """SELECT clan_tag, channel_id, message_id FROM clan_super_troops_board WHERE toggle IS TRUE"""
        fetch = await self.bot.db.fetch(query)

        for clan_tag in [n[0] for n in fetch]:
            clan = await self.bot.coc.get_clan(clan_tag)
            data = await super_troops_board(clan)

            query_channel = """SELECT channel_id, message_id FROM clan_super_troops_board WHERE clan_tag = $1"""
            fetch_channel = await self.bot.db.fetch(query_channel, clan_tag)

            await self.safe_edit_super_troops_board(clan_tag, *[n[0] for n in fetch_channel],
                                                    *[n[1] for n in fetch_channel], data)


def setup(bot):
    bot.add_cog(BoardsSyncer(bot))
