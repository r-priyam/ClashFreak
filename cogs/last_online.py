import asyncio
from datetime import datetime

import coc
import copy
import discord
from discord.ext import commands, tasks

from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


class LastOnline(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.join_batch_data = []
        self.join_batch_lock = asyncio.Lock(loop=bot.loop)

        self.leave_batch_data = []
        self.leave_batch_lock = asyncio.Lock(loop=bot.loop)

        self.donation_batch_data = []
        self.donation_batch_lock = asyncio.Lock(loop=bot.loop)

        self.update_batch_data = []
        self.update_batch_lock = asyncio.Lock(loop=bot.loop)

        self.update.start()
        self.insert_join_data.start()
        self.insert_leave_data.start()
        self.insert_activity.start()

        event_listeners = (self.on_clan_member_update,
                           self.on_clan_member_donation,
                           self.on_clan_member_join,
                           self.on_clan_member_leave)
        self.bot.coc_last_online.add_events(*event_listeners)

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_clan_member_join,
                                          self.on_clan_member_leave,
                                          self.on_clan_member_donation,
                                          self.on_clan_member_update)
        self.update.cancel()
        self.insert_join_data.cancel()
        self.insert_leave_data.cancel()
        self.insert_activity.cancel()

    @tasks.loop(seconds=60)
    async def insert_leave_data(self):
        leave_data_copy = copy.copy(self.leave_batch_data)
        self.leave_batch_data.clear()

        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_tag)
                   SELECT x.clan_name, x.clan_tag, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x(clan_name TEXT, clan_tag TEXT, player_tag TEXT) ON CONFLICT (player_tag)
                   DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag"""
        if leave_data_copy:
            await self.bot.db.execute(query, leave_data_copy)

    @tasks.loop(seconds=60)
    async def insert_join_data(self):
        join_data_copy = copy.copy(self.join_batch_data)
        self.join_batch_data.clear()

        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, donations)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag, x.donations FROM jsonb_to_recordset($1::jsonb)
                   AS x(clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT, donations INT) ON CONFLICT (player_tag)
                   DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag, player_name = excluded.player_name,
                   donations = excluded.donations"""
        if join_data_copy:
            await self.bot.db.execute(query, join_data_copy)

    @tasks.loop(seconds=60)
    async def insert_activity(self):
        donation_data_copy = copy.copy(self.donation_batch_data)
        self.donation_batch_data.clear()

        update_data_copy = copy.copy(self.update_batch_data)
        self.update_batch_data.clear()

        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag, x.last_updated FROM jsonb_to_recordset($1::jsonb)
                   AS x(clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT, last_updated TIMESTAMP) ON CONFLICT (player_tag)
                   DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag, player_name = excluded.player_name,
                   last_updated = excluded.last_updated"""

        if donation_data_copy:
            await self.bot.db.execute(query, donation_data_copy)

        if update_data_copy:
            await self.bot.db.execute(query, update_data_copy)

    @tasks.loop(minutes=30)
    async def update(self):
        await self.bot.wait_until_ready()
        for x in self.bot.last_online_tags:
            clan = await self.bot.coc_last_online.get_clan(x)
            data_to_send = ''
            data_not_avail = ''
            channel_details = await self.bot.db.fetch("SELECT channel_id, message_id FROM clan_last_online_board WHERE clan_tag=$1", x)
            query = await self.bot.db.fetch("SELECT player_name, last_updated, player_tag FROM last_online_data WHERE clan_tag=$1 and last_updated is not null ", x)
            data = {[n[2] for n in query][i]: {"name": [n[0] for n in query][i], "updated": [n[1] for n in query][i]} for i in range(len([n[0] for n in query]))}
            try:
                sorted_tuples = sorted(data.items(), key=lambda i: i[1]["updated"], reverse=True)
                sorted_dict = {k: v for k, v in sorted_tuples}
            except TypeError:
                sorted_tuples = data.items()
                sorted_dict = {k: v for k, v in sorted_tuples}
            for idx, (i, j) in enumerate(sorted_dict.items()):
                val = f"{human_timedelta(j['updated'], accuracy=2, brief=True, suffix=False)}"
                data_to_send += f"{idx + 1:<3} {val:<11} {j['name']}\n"

            query_not_avail = await self.bot.db.fetch(
                "SELECT player_name, last_updated, player_tag FROM last_online_data WHERE clan_tag=$1 and last_updated is NULL", x)
            names_two = [n[0] for n in query_not_avail]
            tags_two = [n[2] for n in query_not_avail]
            online_two = [n[1] for n in query_not_avail]
            data_two = {tags_two[i]: {"name": names_two[i], "online": online_two[i]} for i in range(len(names_two))}
            for idx, (i, j) in enumerate(data_two.items()):
                data_not_avail += f"{idx + 1:<3} {j['name']}\n"

            colour = await clan_embed_colour(clan.level)
            if not query_not_avail:
                e = discord.Embed(description=f"```#  Last Online  In Game Name\n{data_to_send}```", colour=colour,
                                  timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            elif not query:
                e = discord.Embed(description=f"```No Activity recorded yet -\n{data_not_avail}```", colour=colour,
                                  timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            else:
                e = discord.Embed(
                    description=f"```#  Last Online  In Game Name\n{data_to_send}\nNo Activity recorded yet -\n{data_not_avail}```",
                    colour=colour, timestamp=datetime.utcnow())
                e.set_footer(text='Last updated', icon_url=url)
                e.set_author(name=clan.name, icon_url=clan.badge.url)
            try:
                await asyncio.sleep(2)
                channel = self.bot.get_channel([n[0] for n in channel_details][0])
                message = await channel.fetch_message([n[1] for n in channel_details][0])
                await message.edit(embed=e)
            except:
                pass
        self.bot.last_online_sync = datetime.utcnow()

    @coc.ClanEvents.member_name()
    @coc.ClanEvents.member_versus_trophies()
    async def on_clan_member_update(self, old_member, new_member):
        async with self.update_batch_lock:
            self.donation_batch_data.append({'clan_name': old_member.clan.name,
                                             'clan_tag': new_member.clan.tag,
                                             'player_name': new_member.name,
                                             'player_tag': new_member.tag,
                                             'last_updated': datetime.utcnow().isoformat()})

    @coc.ClanEvents.member_donations()
    async def on_clan_member_donation(self, old_member, new_member):
        if new_member.donations == 0:
            pass
        else:
            async with self.donation_batch_lock:
                self.donation_batch_data.append({'clan_name': old_member.clan.name,
                                                 'clan_tag': new_member.clan.tag,
                                                 'player_name': new_member.name,
                                                 'player_tag': new_member.tag,
                                                 'last_updated': datetime.utcnow().isoformat()})

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        p = await self.bot.coc_last_online.get_player(member.tag)
        if p:
            async with self.join_batch_lock:
                self.join_batch_data.append = [{'clan_name': clan.name,
                                                'clan_tag': clan.tag,
                                                'player_name': member.name,
                                                'player_tag': member.tag,
                                                'donations': p.get_achievement('Friend in Need').value + p.get_achievement('Sharing is caring').value
                                                }]

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        async with self.leave_batch_lock:
            self.leave_batch_data.append = [{'clan_name': None,
                                             'clan_tag': None,
                                             'player_tag': member.tag
                                             }]


def setup(bot):
    bot.add_cog(LastOnline(bot))
