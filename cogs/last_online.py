import coc
import discord
import asyncio
from datetime import datetime
from discord.ext import commands, tasks
from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


class LastOnline(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.update.start()
        self.bot.coc_last_online.add_events(self.on_clan_member_update)
        self.bot.coc_last_online.add_events(self.on_clan_member_donation)
        self.bot.coc_last_online.add_events(self.on_clan_member_join)
        self.bot.coc_last_online.add_events(self.on_clan_member_leave)

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_clan_member_join,
                                          self.on_clan_member_leave,
                                          self.on_clan_member_donation,
                                          self.on_clan_member_update)
        self.update.cancel()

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
        now = datetime.utcnow()
        week_day = now.strftime("%A").lower()
        query = await self.bot.db.fetch("SELECT player_tag FROM last_online_data WHERE player_tag=$1", new_member.tag)
        if not query:
            await self.bot.db.execute(
                "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)"
                "VALUES ($1, $2, $3, $4, $5)", old_member.clan.name, new_member.clan.tag, new_member.name,
                new_member.tag, datetime.utcnow())
        else:
            query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2, last_updated=$3 WHERE player_tag=$4"
            await self.bot.db.execute(query_update, new_member.clan.name, new_member.clan.tag, now, new_member.tag)
        if week_day == "sunday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET sunday = sunday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "monday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET monday = monday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "tuesday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET tuesday = tuesday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "wednesday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET wednesday = wednesday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "thursday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET thursday = thursday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "friday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET friday = friday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "saturday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET saturday = saturday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)

    @coc.ClanEvents.member_donations()
    async def on_clan_member_donation(self, old_member, new_member):
        now = datetime.utcnow()
        week_day = now.strftime("%A").lower()
        if new_member.donations == 0:
            pass
        else:
            query = await self.bot.db.fetch("SELECT player_tag FROM last_online_data WHERE player_tag=$1", new_member.tag)
            if not query:
                await self.bot.db.execute(
                    "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)"
                    "VALUES ($1, $2, $3, $4, $5)", old_member.clan.name, new_member.clan.tag, new_member.name,
                    new_member.tag, datetime.utcnow())
            else:
                query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2, last_updated=$3 WHERE player_tag=$4"
                await self.bot.db.execute(query_update, new_member.clan.name, new_member.clan.tag, now, new_member.tag)
        if week_day == "sunday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET sunday = sunday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "monday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET monday = monday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "tuesday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET tuesday = tuesday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "wednesday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET wednesday = wednesday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "thursday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET thursday = thursday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "friday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET friday = friday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)
        elif week_day == "saturday":
            await self.bot.db.execute("UPDATE clan_last_online_board SET saturday = saturday + $1 WHERE clan_tag = $2", 1, new_member.clan.tag)

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        query = await self.bot.db.fetch("SELECT player_tag FROM last_online_data WHERE player_tag=$1", member.tag)
        if not query:
            await self.bot.db.execute(
                "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)"
                "VALUES ($1, $2, $3, $4)", clan.name, clan.tag, member.name, member.tag)
        else:
            pass

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        query = await self.bot.db.fetch("SELECT player_tag FROM last_online_data WHERE player_tag=$1", member.tag)
        if not query:
            pass
        else:
            query_delete = "UPDATE last_online_data SET clan_name = $1, clan_tag = $1 WHERE player_tag = $2"
            await self.bot.db.execute(query_delete, None, member.tag)

    # @coc.WarEvents.war_attack()
    # async def clan_member_war_attack(self, attack, war):
    #     now = datetime.utcnow()
    #     print(attack.attacker_tag, war.clan.name, war.clan.tag, attack.attacker.name)
    #     if war.clan.tag in ['#LVLY9CCY', '#8UQC2RVY', '#9QCP0LLR', '#L9VP28R0']:
    #         query = await self.bot.db.fetch("SELECT player_tag FROM last_online_data WHERE player_tag=$1", attack.attacker_tag)
    #         if not query:
    #             pass
    #         else:
    #             query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2, last_updated=$3 WHERE player_tag=$4"
    #             await self.bot.db.execute(query_update, war.clan.name, war.clan.tag, now,
    #                                       attack.attacker_tag)


def setup(bot):
    bot.add_cog(LastOnline(bot))
