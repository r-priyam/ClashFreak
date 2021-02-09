from discord.ext import commands
import discord
import coc
import pytz
import random
from coc import utils
from datetime import datetime
import asyncio
from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta
from cogs.utils.emojis import labels
from cogs.utils.tasks_helper import embed_update, donation_board

error_colour = 0xff3333
fetch_data = 0x33ccff
IST = pytz.timezone('Asia/Kolkata')


class start_log(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.current_queue = dict()

    @staticmethod
    async def clan_verification(self, ctx, clan):
        if ctx.author.id in [554882868091027456, 753235286066200596]:
            return True
        else:
            total_labels = ["Clan Wars", "Clan War League", "Trophy Pushing", "Friendly Wars", "Clan Games",
                            "Builder Base",
                            "Base Designing", "International", "Farming", "Donations", "Friendly",
                            "Talkative", "Underdog",
                            "Relaxed", "Competitive", "Newbie Friendly"]
            check = self.bot.verified_tags.get(clan.tag, None)
            # query = await self.bot.db.fetch("SELECT guild_id from clan_ver_conf WHERE clan_tag=$1", clan.tag)
            if not check:
                current_queue_check = self.bot.current_queue.get(clan.tag, None)
                if current_queue_check is None:
                    clan_labels = []
                    for label in clan.labels:
                        clan_labels.append(label.name)
                    lab = ""
                    a = [label.name for label in clan.labels]
                    for b in a:
                        lab += f"{labels[b]} {b}\n"

                    res = [x for x in total_labels + clan_labels if x not in total_labels or x not in clan_labels]
                    to_send_label = random.choice(res)
                    self.bot.current_queue[clan.tag] = to_send_label
                    emoji = labels[to_send_label]

                    e = discord.Embed(title='Clan Verification', description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                                                             f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set it to "
                                                                             f"{emoji} **{to_send_label}** to verify your clan. If you have done this already then please "
                                                                             f"wait for at least 2 minutes before running any start command again. **This is a one time process to verify that you are "
                                                                             f"the player of clan.**", timestamp=datetime.utcnow())
                    e.set_thumbnail(url=clan.badge.url)
                    return e
                else:
                    clan_labels = []
                    for label in clan.labels:
                        clan_labels.append(label.name)
                    if self.bot.current_queue.get(clan.tag, None) in clan_labels:
                        await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)""",
                                                  ctx.guild.name, ctx.guild.id, clan.name, clan.tag, True)
                        self.bot.verified_tags[clan.tag] = {'guild_id': ctx.guild.id, 'verified': True}
                        self.bot.current_queue.pop(clan.tag)
                        return True
                    else:
                        lab = ""
                        a = [label.name for label in clan.labels]
                        for b in a:
                            lab += f"{labels[b]} {b}\n"

                        to_send_label = self.bot.current_queue.get(clan.tag, None)
                        emoji = labels[to_send_label]
                        e = discord.Embed(title='Clan Verification',
                                          description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                                      f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set it to "
                                                      f"{emoji} **{to_send_label}** to verify your clan. If you have done this already then please "
                                                      f"wait for at least 2 minutes before running any start command again. **This is a one time process to verify that you are "
                                                      f"the player of clan.**", timestamp=datetime.utcnow())
                        e.set_thumbnail(url=clan.badge.url)
                        return e
            else:
                if ctx.guild.id == check:
                    return True
                else:
                    current_queue_check = self.bot.current_queue.get(clan.tag, None)
                    if current_queue_check is None:
                        clan_labels = []
                        for label in clan.labels:
                            clan_labels.append(label.name)

                        lab = ""
                        a = [label.name for label in clan.labels]
                        for b in a:
                            lab += f"{labels[b]} {b}\n"

                        res = [x for x in total_labels + clan_labels if
                               x not in total_labels or x not in clan_labels]
                        to_send_label = random.choice(res)
                        self.bot.current_queue[clan.tag] = to_send_label
                        emoji = labels[to_send_label]

                        e = discord.Embed(title='Clan Verification',
                                          description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                                      f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set it to "
                                                      f"{emoji} **{to_send_label}** to verify your clan. If you have done this already then please "
                                                      f"wait for at least 2 minutes before running any start command again. **This is a one time process to verify that you are "
                                                      f"the player of clan.**", timestamp=datetime.utcnow())
                        e.set_thumbnail(url=clan.badge.url)
                        return e
                    else:
                        clan_labels = []
                        for label in clan.labels:
                            clan_labels.append(label.name)
                        if self.bot.current_queue.get(clan.tag, None) in clan_labels:
                            query = "UPDATE clan_ver_conf SET guild_name=$1, guild_id=$2, clan_name=$3, clan_tag=$4, state=$5 WHERE clan_tag=$6"
                            await self.bot.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag,
                                                      True, clan.tag)
                            self.bot.verified_tags[clan.tag] = {'guild_id': ctx.guild.id, 'verified': True}
                            self.bot.current_queue.pop(clan.tag)
                            return True
                        else:
                            lab = ""
                            a = [label.name for label in clan.labels]
                            for b in a:
                                lab += f"{labels[b]} {b}\n"

                            to_send_label = self.bot.current_queue.get(clan.tag, None)
                            emoji = labels[to_send_label]
                            e = discord.Embed(title='Clan Verification',
                                              description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                                          f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set it to "
                                                          f"{emoji} **{to_send_label}** to verify your clan. If you have done this already then please "
                                                          f"wait for at least 2 minutes before running any start command again. **This is a one time process to verify that you are "
                                                          f"the player of clan.**", timestamp=datetime.utcnow())
                            e.set_thumbnail(url=clan.badge.url)
                            return e

    @staticmethod
    async def last_online_message(self, clan_tag):
        clan = await self.bot.coc.get_clan(clan_tag)
        async for member in clan.get_detailed_members():
            player_check = await self.bot.db.fetch("SELECT player_name FROM last_online_data WHERE player_tag=$1",
                                                   member.tag)
            if not player_check:
                await self.bot.db.execute(
                    "INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated)"
                    "VALUES ($1, $2, $3, $4, $5)", clan.name, clan.tag, member.name, member.tag, None)
            else:
                query_update = "UPDATE last_online_data SET clan_name=$1, clan_tag=$2 WHERE player_tag=$3"
                await self.bot.db.execute(query_update, clan.name, clan.tag, member.tag)
        data_to_send = ''
        data_not_avail = ''
        query = await self.bot.db.fetch("SELECT player_name, last_updated FROM last_online_data WHERE clan_tag=$1 and last_updated is not null ", clan_tag)
        names = [n[0] for n in query]
        online = [n[1] for n in query]
        data = {names[i]: online[i] for i in range(len(names))}
        try:
            sorted_tuples = sorted(data.items(), key=lambda i: i[1], reverse=True)
            sorted_dict = {k: v for k, v in sorted_tuples}
        except TypeError:
            sorted_tuples = data.items()
            sorted_dict = {k: v for k, v in sorted_tuples}
        for idx, (i, j) in enumerate(sorted_dict.items()):
            val = f"{human_timedelta(j, brief=True, suffix=False)}"
            data_to_send += f"{idx + 1:<3} {val:<11} {i}\n"

        query_not_avail = await self.bot.db.fetch("SELECT player_name, last_updated FROM last_online_data WHERE clan_tag=$1 and last_updated is NULL", clan_tag)
        names_two = [n[0] for n in query_not_avail]
        online_two = [n[1] for n in query_not_avail]
        data_two = {names_two[i]: online_two[i] for i in range(len(names_two))}
        for idx, i in enumerate(data_two):
            data_not_avail += f"{idx + 1:<3} {i}\n"

        colour = await clan_embed_colour(clan.level)
        if not query_not_avail:
            e = discord.Embed(description=f"```#  Last Online  In Game Name\n{data_to_send}```", colour=colour,
                              timestamp=datetime.utcnow())
            e.set_author(name=clan.name, icon_url=clan.badge.url)
        elif not query:
            e = discord.Embed(description=f"```No Activity recorded yet -\n{data_not_avail}```", colour=colour,
                              timestamp=datetime.utcnow())
            e.set_author(name=clan.name, icon_url=clan.badge.url)
        else:
            e = discord.Embed(
                description=f"```#  Last Online  In Game Name\n{data_to_send}\nNo Activity recorded yet -\n{data_not_avail}```",
                colour=colour, timestamp=datetime.utcnow())
            e.set_author(name=clan.name, icon_url=clan.badge.url)
        return e

    @commands.group(name="start")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.cooldown(2, 5, commands.BucketType.guild)
    async def start(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}start are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start embed #CLANTAG           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start clanlog #CLANTAG         `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start cgboard #CLANTAG         `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start warfeed #CLANTAG         `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start lastonline #CLANTAG      `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start donationboard #CLANTAG   `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start embed #ABC               `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start clanlog #ABC             `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start cgboard #ABC             `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start warfeed #ABC             `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start lastonline #ABC          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}start donationboard #ABC       `\n\n"
                                          f"**START CG BOARD before CG STARTS if you are starting for the first time!**\nPlease run **{self.bot.prefixes.get(ctx.guild.id, '+')}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @start.command()
    async def embed(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clanmessage WHERE clan_tag = $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan Embed",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(description=f"Clan Embed for {clan_tag} is already running in <#{ctx.channel.id}>. If you have deleted it by mistake then"
                                          f" stop it by doing **{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed {clan_tag}** and then again start one.")
            await ctx.send(embed=e)
            return
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clanmessage WHERE clan_tag LIKE $1", clan_tag)
        if not query:
            clan_check = await start_log.clan_verification(self, ctx, clan)
            if clan_check is True:
                def check(abc):
                    return abc.author.id == ctx.author.id and abc.channel == ctx.channel

                await ctx.send(embed=discord.Embed(description="Do you want to add any Requirements in your clan embed message? Please only reply with `Yes/yes or No/no`.", color=fetch_data))
                try:
                    message = await self.bot.wait_for("message", check=check, timeout=120.0)
                except asyncio.TimeoutError:
                    e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                    return await ctx.send(embed=e)
                if message.content.lower() == 'yes':
                    e = discord.Embed(description="What is your clan requirements? Please make sure that your clan requirements shouldn't exceed 100 Characters.", color=fetch_data)
                    await ctx.send(embed=e)
                    try:
                        message = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                        return await ctx.send(embed=e)
                    if len(message.content) > 100:
                        e = discord.Embed(description=f"Your requirements char length is exceeding 100. It's {len(message.content)} at the moment.\n"
                                                      f"Please run the command again and make sure that it shouldn't cross 100. Thank you :smiley:", color=error_colour)
                        return await ctx.send(embed=e)
                    else:
                        a = await embed_update(clan, message.content)
                        m = await ctx.send(embed=a)
                        await self.bot.db.execute(
                            "INSERT INTO clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, requirements)"
                            "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", m.guild.name, m.guild.id, m.channel.name, m.channel.id,
                            m.id, clan.name, clan.tag, message.content)
                        e = discord.Embed(
                            description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                        await ctx.send(embed=e, delete_after=10)
                elif message.content.lower() == 'no':
                    a = await embed_update(clan, None)
                    m = await ctx.send(embed=a)
                    await self.bot.db.execute(
                        "INSERT INTO clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, requirements)"
                        "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                        m.id, clan.name, clan.tag, None)
                    e = discord.Embed(
                        description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                    await ctx.send(embed=e, delete_after=10)
                else:
                    await ctx.send(embed=discord.Embed(description="I didn't expected this response..Please only reply with `Yes/yes or No/no`. Please run the command again!", color=error_colour))
            else:
                await ctx.send(embed=clan_check)
        else:
            clan_check = await start_log.clan_verification(self, ctx, clan)
            if clan_check is True:
                def check(abc):
                    return abc.author.id == ctx.author.id and abc.channel == ctx.channel
                await ctx.send(embed=discord.Embed(description="Do you want to add any Requirements in your clan embed message? Please only reply with `Yes/yes or No/no`.", color=fetch_data))
                try:
                    message = await self.bot.wait_for("message", check=check, timeout=120.0)
                except asyncio.TimeoutError:
                    e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                    return await ctx.send(embed=e)
                if message.content.lower() == 'yes':
                    e = discord.Embed(
                        description="What is your clan requirements? Please make sure that your clan requirements shouldn't exceed 100 Characters.", color=fetch_data)
                    await ctx.send(embed=e)
                    try:
                        message = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        e = discord.Embed(description="You took too long! Please run the command again")
                        return await ctx.send(embed=e)
                    if len(message.content) > 100:
                        e = discord.Embed(description=f"Your requirements char length is exceeding 100. It's {len(message.content)} at the moment.\n"
                                                      f"Please run the command again and make sure that it shouldn't cross 100. Thank you :smiley:", color=fetch_data)
                        await ctx.send(embed=e)
                    else:
                        if None in previous_channel:
                            a = await embed_update(clan, message.content)
                            m = await ctx.send(embed=a)
                            query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements = $6 WHERE clan_tag = $7"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, message.content,
                                                      clan_tag)
                            e = discord.Embed(
                                description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                            await ctx.send(embed=e, delete_after=10)
                        else:
                            if ctx.channel.id in previous_channel:
                                await ctx.message.delete()
                                await ctx.send(embed=discord.Embed(
                                    description=f'Clan Embed for {clan_tag} is already running in {ctx.channel.mention}\n'
                                                f'This message will be automatically deleted after 10 Seconds.'), colour=error_colour, delete_after=10)
                            else:
                                try:
                                    e = discord.Embed(
                                        description=f'Stopped Clan-Embed in <#{previous_channel[0]}>\nStarted Clan-Embed in <#{ctx.channel.id}>', color=fetch_data)
                                    await self.bot.get_channel(*previous_channel).send(embed=e)
                                except AttributeError:
                                    pass
                                a = await embed_update(clan, message.content)
                                m = await ctx.send(embed=a)
                                query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements = $6 WHERE clan_tag = $7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                          ctx.channel.id, m.id, message.content,
                                                          clan_tag)
                                e = discord.Embed(
                                    description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                                await ctx.send(embed=e, delete_after=10)
                elif message.content.lower() == 'no':
                    if None in previous_channel:
                        a = await embed_update(clan, None)
                        m = await ctx.send(embed=a)
                        query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements = $7 WHERE clan_tag = $6"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag, None)
                        e = discord.Embed(
                            description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                        await ctx.send(embed=e, delete_after=10)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan Embed for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds.'), colour=error_colour, delete_after=10)
                        else:
                            try:
                                e = discord.Embed(
                                    description=f'Stopped Clan-Embed in <#{previous_channel[0]}>\nStarted Clan-Embed in <#{ctx.channel.id}>', color=fetch_data)
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            a = await embed_update(clan, None)
                            m = await ctx.send(embed=a)
                            query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements=$7 WHERE clan_tag = $6"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag, None)
                            e = discord.Embed(
                                description='Started\nThis message will be automatically deleted after 10 Seconds', color=fetch_data)
                            await ctx.send(embed=e, delete_after=10)
                            return
                else:
                    await ctx.send(embed=discord.Embed(description="I didn't expected this response..Please only reply with `Yes/yes or No/no`. Please run the command again!", color=error_colour))
            else:
                await ctx.send(embed=clan_check)

    @start.command()
    async def clanlog(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_member_log WHERE clan_tag LIKE $1", clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag LIKE $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan Logs",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(description=f'Clan Members log for {clan_tag} is already running in <#{ctx.channel.id}>')
            await ctx.send(embed=e)
        else:
            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    self.bot.clan_member_logs_tags.append(clan_tag)
                    await self.bot.db.execute("INSERT INTO clan_member_log (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)"
                                              "VALUES ($1, $2, $3, $4, $5, $6)", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name, clan_tag)
                    e = discord.Embed(description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan-Member Logs in <#{ctx.channel.id}>.",
                                      colour=0x00afff,
                                      timestamp=datetime.utcnow())
                    await ctx.send(embed=e)
                else:
                    await ctx.send(embed=clan_check)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if None in previous_channel:
                        query_update = "UPDATE clan_member_log SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                  ctx.channel.id, clan_tag)
                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Tracking in <#{ctx.channel.id}>.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await ctx.send(embed=e)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan log for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds'), delete_after=10)
                        else:
                            try:
                                e = discord.Embed(description=f'Stopped Clan-Member logs in <#{previous_channel[0]}>\nStarted Clan-Member logs in <#{ctx.channel.id}>')
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            query_update = "UPDATE clan_member_log SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan_tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Tracking in <#{ctx.channel.id}>.",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e)
                else:
                    await ctx.send(embed=clan_check)

    @start.command()
    async def lastonline(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE $1", clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_last_online_board WHERE clan_tag LIKE $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan Last online board",
                colour=error_colour)
            await ctx.send(embed=embed)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(description=f'Clan Last online board for {clan_tag} is already running in <#{ctx.channel.id}>')
            await ctx.send(embed=e)
        else:
            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    data = await self.last_online_message(self, clan_tag)
                    m = await ctx.send(embed=data)
                    self.bot.last_online_tags.append(clan_tag)
                    await self.bot.db.execute(
                        "INSERT INTO clan_last_online_board (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag, message_id)"
                        "VALUES ($1, $2, $3, $4, $5, $6, $7)", ctx.guild.name, ctx.guild.id, ctx.channel.name,
                        ctx.channel.id, clan.name, clan_tag, m.id)
                    e = discord.Embed(
                        description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan last online board in <#{ctx.channel.id}>.\n"
                                    f"This message will be automatically deleted after 10 seconds",
                        colour=0x00afff,
                        timestamp=datetime.utcnow())
                    await ctx.send(embed=e, delete_after=10)
                else:
                    await ctx.send(embed=clan_check)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if None in previous_channel:
                        data = await self.last_online_message(self, clan_tag)
                        m = await ctx.send(embed=data)
                        query_update = "UPDATE clan_last_online_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag=$6"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag)
                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan last online board in <#{ctx.channel.id}>.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await ctx.send(embed=e)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan last online board for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds'), delete_after=10)
                        else:
                            try:
                                e = discord.Embed(
                                    description=f'Stopped Clan last online board in <#{previous_channel[0]}>\nStarted Clan last online board in <#{ctx.channel.id}>')
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            data = await self.last_online_message(self, clan_tag)
                            m = await ctx.send(embed=data)
                            query_update = "UPDATE clan_last_online_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag = $6"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Last online board in <#{ctx.channel.id}>."
                                            f"This message will be automatically deleted after 10 seconds",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e, delete_after=10)
                else:
                    await ctx.send(embed=clan_check)

    @start.command()
    async def trophies(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_trophies_board WHERE clan_tag LIKE $1", clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_trophies_board WHERE clan_tag LIKE $1",
                                           clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan Trophy board",
                colour=error_colour)
            await ctx.send(embed=embed)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(
                description=f'Clan Trophy board for {clan_tag} is already running in <#{ctx.channel.id}>')
            await ctx.send(embed=e)
        else:
            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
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
                    m = await ctx.send(embed=embed)
                    await self.bot.db.execute(
                        "INSERT INTO clan_trophies_board (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag, message_id)"
                        "VALUES ($1, $2, $3, $4, $5, $6, $7)", ctx.guild.name, ctx.guild.id, ctx.channel.name,
                        ctx.channel.id, clan.name, clan_tag, m.id)
                    e = discord.Embed(
                        description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Trophies board in <#{ctx.channel.id}>.\n"
                                    f"This message will be automatically deleted after 10 seconds",
                        colour=0x00afff,
                        timestamp=datetime.utcnow())
                    await ctx.send(embed=e, delete_after=10)
                else:
                    await ctx.send(embed=clan_check)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if None in previous_channel:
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
                        m = await ctx.send(embed=embed)
                        query_update = "UPDATE clan_trophies_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag=$6"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                  ctx.channel.id, m.id, clan_tag)
                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Trophies board in <#{ctx.channel.id}>.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await ctx.send(embed=e)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan trophies board for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds'),
                                delete_after=10)
                        else:
                            try:
                                e = discord.Embed(
                                    description=f'Stopped Clan Trophies board in <#{previous_channel[0]}>\nStarted Clan Trophies board in <#{ctx.channel.id}>')
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            e = ""
                            i = 00
                            colour = await clan_embed_colour(clan.level)
                            async for player in clan.get_detailed_members():
                                i += 0o1
                                name = player.name
                                attack_win = player.attack_wins
                                defense_win = player.defense_wins
                                e += f'{i:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n'
                            embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```',
                                                  colour=colour, timestamp=datetime.utcnow())
                            embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
                            embed.set_footer(icon_url=self.bot.user.avatar_url, text="Last Updated")
                            m = await ctx.send(embed=embed)
                            query_update = "UPDATE clan_trophies_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag = $6"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                      ctx.channel.id, m.id, clan_tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Trophies board in <#{ctx.channel.id}>."
                                            f"This message will be automatically deleted after 10 seconds",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e, delete_after=10)
                else:
                    await ctx.send(embed=clan_check)

    @start.command()
    async def donationboard(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_donation_board WHERE clan_tag = $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan Donationboard",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(
                description=f"Clan Donation board for {clan_tag} is already running in <#{ctx.channel.id}>. If you have deleted it by mistake then"
                            f" stop it by doing **{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard {clan_tag}** and then again start one.")
            await ctx.send(embed=e)
            return
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_donation_board WHERE clan_tag LIKE $1", clan_tag)
        if not query:
            clan_check = await start_log.clan_verification(self, ctx, clan)
            if clan_check is True:
                if clan.member_count <= 30:
                    donation_message = await donation_board(clan)
                    msg_1 = await ctx.send(embed=donation_message[0])
                    msg_2 = None
                    await self.bot.db.execute(
                        "INSERT INTO clan_donation_board (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, message_id_2)"
                        "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", ctx.guild.name, ctx.guild.id, ctx.channel.name,
                        ctx.channel.id, msg_1.id, clan.name, clan.tag, msg_2)
                    e = discord.Embed(
                        description='Started\nThis message will be automatically deleted after 10 Seconds')
                    await ctx.send(embed=e, delete_after=10)
                else:
                    donation_message = await donation_board(clan)
                    msg_1 = await ctx.send(embed=donation_message[0])
                    msg_2 = await ctx.send(embed=donation_message[1])
                    await self.bot.db.execute(
                        "INSERT INTO clan_donation_board (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, message_id_2)"
                        "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", ctx.guild.name, ctx.guild.id, ctx.channel.name,
                        ctx.channel.id, msg_1.id, clan.name, clan.tag, msg_2.id)
                    e = discord.Embed(
                        description='Started\nThis message will be automatically deleted after 10 Seconds')
                    await ctx.send(embed=e, delete_after=10)
            else:
                await ctx.send(embed=clan_check)
        else:
            clan_check = await start_log.clan_verification(self, ctx, clan)
            if clan_check is True:
                if None in previous_channel:
                    if clan.member_count <= 30:
                        donation_message = await donation_board(clan)
                        msg_1 = await ctx.send(embed=donation_message[0])
                        msg_2 = None
                        query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                  msg_1.id, msg_2, clan_tag)
                        e = discord.Embed(
                            description='Started\nThis message will be automatically deleted after 10 Seconds')
                        await ctx.send(embed=e, delete_after=10)
                        return
                    else:
                        donation_message = await donation_board(clan)
                        msg_1 = await ctx.send(embed=donation_message[0])
                        msg_2 = await ctx.send(embed=donation_message[1])
                        query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                  msg_1.id, msg_2.id, clan_tag)
                        e = discord.Embed(description='Started\nThis message will be automatically deleted after 10 Seconds')
                        await ctx.send(embed=e, delete_after=10)
                else:
                    if ctx.channel.id in previous_channel:
                        await ctx.message.delete()
                        await ctx.send(embed=discord.Embed(description=f'Donation board for {clan_tag} is already running in {ctx.channel.mention}\n'
                                                                       f'This message will be automatically deleted after 10 seconds'), delete_after=10)
                    elif clan.member_count <= 30:
                        try:
                            e = discord.Embed(
                                description=f'Stopped Clan-Donation board in <#{previous_channel[0]}>\nStarted Clan-Donation board in <#{ctx.channel.id}>')
                            await self.bot.get_channel(*previous_channel).send(embed=e)
                        except AttributeError:
                            pass
                        donation_message = await donation_board(clan)
                        msg_1 = await ctx.send(embed=donation_message[0])
                        msg_2 = None
                        query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                  msg_1.id, msg_2, clan_tag)
                        e = discord.Embed(
                            description='Started\nThis message will be automatically deleted after 10 Seconds')
                        await ctx.send(embed=e, delete_after=10)
                        return
                    else:
                        try:
                            e = discord.Embed(
                                description=f'Stopped Clan-Donation board in <#{previous_channel[0]}>\nStarted Clan-Donation board in <#{ctx.channel.id}>')
                            await self.bot.get_channel(*previous_channel).send(embed=e)
                        except AttributeError:
                            pass
                        donation_message = await donation_board(clan)
                        msg_1 = await ctx.send(embed=donation_message[0])
                        msg_2 = await ctx.send(embed=donation_message[1])
                        query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                  msg_1.id, msg_2.id, clan_tag)
                        e = discord.Embed(description='Started\nThis message will be automatically deleted after 10 Seconds')
                        await ctx.send(embed=e, delete_after=10)
            else:
                await ctx.send(embed=clan_check)

    @start.command()
    async def cgboard(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_cg_board WHERE clan_tag LIKE $1", clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_cg_board WHERE clan_tag LIKE $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan games board!",
                colour=error_colour)
            await ctx.send(embed=embed)
        elif not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(description=f'Clan games board for {clan_tag} is already running in <#{ctx.channel.id}>.')
            await ctx.send(embed=e)
        else:
            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    self.bot.clan_games_tags.append(clan_tag)
                    await self.bot.db.execute("INSERT INTO clan_cg_board (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)"
                                              "VALUES ($1, $2, $3, $4, $5, $6)", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name, clan_tag)
                    async for player in clan.get_detailed_members():
                        player_db = await self.bot.db.fetch("SELECT new_points FROM clan_games_points WHERE player_tag=$1", player.tag)
                        if not player_db:
                            await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag)VALUES
                                 ($1, $2, $3, $4, $5, $6, $7, $8)""", player.name, player.tag, player.get_achievement("Games Champion").value, datetime.utcnow().strftime("%B"), 0, datetime.utcnow(),
                                                      player.clan.name, player.clan.tag)
                        else:
                            if None in [n[0] for n in player_db]:
                                await self.bot.db.execute("UPDATE clan_games_points SET new_points = $1, last_updated = $2, clan_name = $3, clan_tag = $4, cg_point = $5 WHERE player_tag = $6",
                                                          0, datetime.utcnow(), player.clan.name, player.clan.tag, player.get_achievement("Games Champion").value, player.tag)
                            else:
                                await self.bot.db.execute(
                                    "UPDATE clan_games_points SET last_updated=$1, clan_name=$2, clan_tag=$3, cg_point=$4 WHERE player_tag=$5",
                                    datetime.utcnow(), player.clan.name, player.clan.tag, player.get_achievement("Games Champion").value, player.tag)
                    e = discord.Embed(description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan Games board in <#{ctx.channel.id}>.",
                                      colour=0x00afff,
                                      timestamp=datetime.utcnow())
                    await ctx.send(embed=e)
                else:
                    await ctx.send(embed=clan_check)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if None in previous_channel:
                        query_update = "UPDATE clan_cg_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                        await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan_tag)
                        async for player in clan.get_detailed_members():
                            player_db = await self.bot.db.fetch("SELECT new_points FROM clan_games_points WHERE player_tag=$1", player.tag)
                            if not player_db:
                                await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag)VALUES
                             ($1, $2, $3, $4, $5, $6, $7, $8)""", player.name, player.tag, player.get_achievement("Games Champion").value, datetime.utcnow().strftime("%B"), 0, datetime.utcnow(),
                                                          player.clan.name, player.clan.tag)
                            else:
                                if None in [n[0] for n in player_db]:
                                    await self.bot.db.execute(
                                        "UPDATE clan_games_points SET new_points = $1, last_updated = $2, clan_name = $3, clan_tag = $4, cg_point = $5 WHERE player_tag = $6",
                                        0, datetime.utcnow(), player.clan.name, player.clan.tag,
                                        player.get_achievement("Games Champion").value, player.tag)
                                else:
                                    await self.bot.db.execute(
                                        "UPDATE clan_games_points SET last_updated=$1, clan_name=$2, clan_tag=$3, cg_point=$4 WHERE player_tag=$5",
                                        datetime.utcnow(), player.clan.name, player.clan.tag,
                                        player.get_achievement("Games Champion").value, player.tag)

                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan games board in <#{ctx.channel.id}>.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await ctx.send(embed=e)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan games board for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds'), delete_after=10)
                        else:
                            try:
                                e = discord.Embed(description=f'Stopped Clan games board in <#{previous_channel[0]}>\nStarted Clan games board in <#{ctx.channel.id}>')
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            query_update = "UPDATE clan_cg_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan_tag)
                            async for player in clan.get_detailed_members():
                                player_db = await self.bot.db.fetch("SELECT new_points FROM clan_games_points WHERE player_tag=$1", player.tag)
                                if not player_db:
                                    await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag)VALUES
                                 ($1, $2, $3, $4, $5, $6, $7, $8)""", player.name, player.tag, player.get_achievement("Games Champion").value, datetime.utcnow().strftime("%B"), 0, datetime.utcnow(),
                                                              player.clan.name, player.clan.tag)
                                else:
                                    if None in [n[0] for n in player_db]:
                                        await self.bot.db.execute(
                                            "UPDATE clan_games_points SET new_points = $1, last_updated = $2, clan_name = $3, clan_tag = $4, cg_point = $5 WHERE player_tag = $6",
                                            0, datetime.utcnow(), player.clan.name, player.clan.tag,
                                            player.get_achievement("Games Champion").value, player.tag)
                                    else:
                                        await self.bot.db.execute(
                                            "UPDATE clan_games_points SET last_updated=$1, clan_name=$2, clan_tag=$3, cg_point=$4 WHERE player_tag=$5",
                                            datetime.utcnow(), player.clan.name, player.clan.tag,
                                            player.get_achievement("Games Champion").value, player.tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan games board in <#{ctx.channel.id}>.",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e)
                else:
                    await ctx.send(embed=clan_check)

    @start.command()
    async def warfeed(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        query = await self.bot.db.fetch("SELECT clan_tag FROM clan_war_feed WHERE clan_tag LIKE $1", clan_tag)
        previous = await self.bot.db.fetch("SELECT channel_id FROM clan_war_feed WHERE clan_tag LIKE $1", clan_tag)
        previous_channel = [n[0] for n in previous]
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide me the Clan Tag to link in this channel for Clan War Feed!",
                colour=error_colour)
            await ctx.send(embed=embed)
        elif not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        if ctx.channel.id in previous_channel:
            e = discord.Embed(description=f'Clan War Feed for {clan_tag} is already running in <#{ctx.channel.id}>.')
            await ctx.send(embed=e)
        else:
            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if clan.public_war_log is False:
                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.\n"
                                        f"Clan War Log is Private. **Normal War Updates won't be posted**. CWL War Updates will be posted when it will start.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await self.bot.db.execute("""INSERT INTO clan_war_feed (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)VALUES
                                                         ($1, $2, $3, $4, $5, $6)""", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, ctx.clan.name,
                                                  ctx.clan.tag)
                        await ctx.send(embed=e)
                    else:
                        e = discord.Embed(
                            description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.",
                            colour=0x00afff,
                            timestamp=datetime.utcnow())
                        await self.bot.db.execute("""INSERT INTO clan_war_feed (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)VALUES
                                                                                 ($1, $2, $3, $4, $5, $6)""",
                                                  ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                  ctx.clan.name,
                                                  ctx.clan.tag)
                        await ctx.send(embed=e)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    if None in previous_channel:
                        if clan.public_war_log is False:
                            query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                      ctx.channel.id, clan_tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.\n"
                                            f"Clan War Log is Private. **Normal War Updates won't be posted**. CWL War Updates will be posted when it will start.",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e)
                        else:
                            query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                      ctx.channel.id, clan_tag)
                            e = discord.Embed(
                                description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.",
                                colour=0x00afff,
                                timestamp=datetime.utcnow())
                            await ctx.send(embed=e)
                    else:
                        if ctx.channel.id in previous_channel:
                            await ctx.message.delete()
                            await ctx.send(embed=discord.Embed(
                                description=f'Clan War Feed for {clan_tag} is already running in {ctx.channel.mention}\n'
                                            f'This message will be automatically deleted after 10 Seconds'), delete_after=10)
                        else:
                            try:
                                e = discord.Embed(description=f'Stopped Clan-War Feed in <#{previous_channel[0]}>\nStarted Clan-War Feed in <#{ctx.channel.id}>')
                                await self.bot.get_channel(*previous_channel).send(embed=e)
                            except AttributeError:
                                pass
                            if clan.public_war_log is False:
                                query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                          ctx.channel.id, clan_tag)
                                e = discord.Embed(
                                    description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.\n"
                                                f"Clan War Log is Private. **Normal War Updates won't be posted**. CWL War Updates will be posted when it will start.",
                                    colour=0x00afff,
                                    timestamp=datetime.utcnow())
                                await ctx.send(embed=e)
                            else:
                                query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                          ctx.channel.id, clan_tag)
                                e = discord.Embed(
                                    description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n\nStarted Clan War Feed in <#{ctx.channel.id}>.",
                                    colour=0x00afff,
                                    timestamp=datetime.utcnow())
                                await ctx.send(embed=e)
                else:
                    await ctx.send(embed=clan_check)


class stop_log(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="stop")
    @commands.has_guild_permissions(manage_guild=True)
    async def stop(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}stop are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed #CLANTAG            `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop clanlog #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop cgboard #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop warfeed #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop lastonline #CLANTAG       `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard #CLANTAG    `\n\n"
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed #ABC                `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop clanlog #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop cgboard #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop warfeed #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop lastonline #ABC           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard #ABC        `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @stop.command()
    async def clanlog(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(description="Please provide the Clan Tag", colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_member_log WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_member_logs_tags.remove(clan_tag)
            query_update = "UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan Log in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"I can't find any clan log running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")

    @stop.command()
    async def lastonline(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_last_online_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query] and clan_tag in [n[0] for n in query]:
            self.bot.last_online_tags.remove(clan_tag)
            query_update = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan Last online board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(
                f"I can't find any clan last online board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")

    @stop.command()
    async def cgboard(self, ctx, clan_tag=None):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        elif not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_cg_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            self.bot.clan_games_tags.remove(clan_tag)
            query_update = "UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan games board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"I can't find any clan games board running in this server for the given clan tag ({clan_tag}). Probably try starting one first?")

    @stop.command()
    async def embed(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(
                description="You didn't give me a proper tag! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clanmessage WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clanmessage SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Clan Embed in {ctx.channel.mention} for {clan.name} - {clan.tag}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan embed running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def donationboard(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour))
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=discord.Embed(description="Clan Not Found! Please check your tag!", colour=error_colour))
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clan_donation_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Donation Board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan donation board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def trophies(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(
                description="Please provide the Clan Tag",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            await ctx.send(embed=discord.Embed(description="You didn't give me a proper tag! Please check your tag!", colour=error_colour))
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            await ctx.send(embed=discord.Embed(description="Clan Not Found! Please check your tag!", colour=error_colour))
            return
        query = await self.bot.db.fetch("SELECT guild_id FROM clan_trophies_board WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL",
            clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_trophies_board SET channel_id=NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            e = discord.Embed(description=f"Stopped Trophy Board in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=e)
        else:
            e = discord.Embed(description=f"I can't find any clan trophy board running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")
            await ctx.send(embed=e)

    @stop.command()
    async def warfeed(self, ctx, clan_tag=None):
        if not clan_tag:
            embed = discord.Embed(description="Please provide the Clan Tag", colour=error_colour)
            await ctx.send(embed=embed)
            return
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(description="You didn't give me a proper tag! Please check your tag!",
                                  colour=error_colour)
            await ctx.send(embed=embed)
            return
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(
                description="Clan Not Found! Please check your tag!",
                colour=error_colour)
            await ctx.send(embed=embed)
            return
        query = await self.bot.db.fetch(
            "SELECT guild_id FROM clan_war_feed WHERE clan_tag LIKE $1 AND channel_id IS NOT NULL", clan_tag)
        if ctx.guild.id in [n[0] for n in query]:
            query_update = "UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1"
            await self.bot.db.execute(query_update, clan_tag)
            embed = discord.Embed(description=f"Stopped Clan-War Feed in {ctx.channel.mention} for {clan.name}")
            await ctx.send(embed=embed)
        else:
            await ctx.send(
                f"I can't find any Clan-War Feed running in this server for the given clan tag ({clan_tag}). Probably try starting one first.")


def setup(bot):
    bot.add_cog(start_log(bot))
    bot.add_cog(stop_log(bot))