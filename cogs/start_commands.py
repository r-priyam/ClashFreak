import coc
import pytz
import random
import asyncio
import discord

from coc import utils
from datetime import datetime
from discord.ext import commands
from cogs.utils.emojis import labels
from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta
from cogs.utils.tasks_helper import embed_update, donation_board

error_colour = 0xff3333
fetch_data = 0x33ccff
IST = pytz.timezone('Asia/Kolkata')


class start_log(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.current_queue = dict()

    @staticmethod
    def tag_error():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "Please provide the clan tag!"
        return embed

    @staticmethod
    def proper_tag_error():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "Looks like tag is invalid? Provide me the correct tag please!"
        return embed

    @staticmethod
    def error_not_found():
        embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
        embed.description = "No clan found, Please check your tag!"
        return embed

    @staticmethod
    def already_running_error(ctx, check: int, clan, detail):
        if check == 1:
            embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"{detail} is already running in {ctx.channel.mention}. If you have deleted it by mistake " \
                                f"then first stop it and then start it again. This message will be automatically " \
                                f"deleted after 10 Seconds"
            embed.set_thumbnail(url=clan.badge.small)
            return embed
        else:
            embed = discord.Embed(colour=error_colour, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"{detail} is already running in {ctx.channel.mention}. This message will be automatically " \
                                f"deleted after 10 Seconds"
            embed.set_thumbnail(url=clan.badge.small)
            return embed

    @staticmethod
    def stop_message(clan, ctx, room_id, detail):
        embed = discord.Embed(colour=0x2ECC71, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.description = f"Stopped {detail} in <#{room_id}>\nStarted {detail} in {ctx.channel.mention}"
        embed.set_footer(text=f"Action By {ctx.author}")
        embed.set_thumbnail(url=clan.badge.small)
        return embed

    @staticmethod
    def start_message(ctx, clan, detail, check: int):
        if check == 1:
            embed = discord.Embed(colour=0x2ECC71, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"Started {detail} in {ctx.channel.mention}"
            embed.set_footer(text=f"Action By {ctx.author}")
            embed.set_thumbnail(url=clan.badge.small)
            return embed
        elif check == 2:
            embed = discord.Embed(colour=0x2ECC71, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"Started {detail} in {ctx.channel.mention}.\n" \
                                f"Clan War Log is Private. **Normal War Updates won't be posted**. " \
                                f"CWL War Updates will be posted when it will start."
            embed.set_footer(text=f"Action By {ctx.author}")
            embed.set_thumbnail(url=clan.badge.small)
            return embed
        else:
            embed = discord.Embed(colour=0x2ECC71, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"Started {detail} in {ctx.channel.mention}.\nThis message will be automatically deleted after 10 seconds."
            embed.set_footer(text=f"Action By {ctx.author}")
            embed.set_thumbnail(url=clan.badge.small)
            return embed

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
            check = await self.bot.db.fetch("SELECT guild_id from clan_ver_conf WHERE clan_tag=$1", clan.tag)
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
                        await self.bot.db.execute("""INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) VALUES ($1, $2, $3, $4, $5)""",
                                                  ctx.guild.name, ctx.guild.id, clan.name, clan.tag, True)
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
                if ctx.guild.id in [n[0] for n in check]:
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
            val = f"{human_timedelta(j, accuracy=2, brief=True, suffix=False)}"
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
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}start are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}start embed #CLANTAG           `\n"
                                          f"• `{ctx.prefix}start clanlog #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start cgboard #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start warfeed #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start lastonline #CLANTAG      `\n"
                                          f"• `{ctx.prefix}start donationboard #CLANTAG   `\n\n"
                                          f"**Example**\n"
                                          f"• `{ctx.prefix}start embed #ABC               `\n"
                                          f"• `{ctx.prefix}start clanlog #ABC             `\n"
                                          f"• `{ctx.prefix}start cgboard #ABC             `\n"
                                          f"• `{ctx.prefix}start warfeed #ABC             `\n"
                                          f"• `{ctx.prefix}start lastonline #ABC          `\n"
                                          f"• `{ctx.prefix}start donationboard #ABC       `\n\n"
                                          f"Run **{ctx.prefix}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @start.command()
    async def embed(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT channel_id, clan_tag, channel_id FROM clanmessage WHERE clan_tag=$1", clan_tag)
            if ctx.channel.id in [n[0] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan embed'), delete_after=10)
                return

            if not query:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    def check(abc):
                        return abc.author.id == ctx.author.id and abc.channel == ctx.channel

                    await ctx.send(embed=discord.Embed(description="Do you want to add any Requirements in your clan embed message? "
                                                                   "Please only reply with `Yes/yes or No/no`.", color=fetch_data))

                    try:
                        message = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                        return await ctx.send(embed=e)

                    if message.content.lower() == 'yes':
                        e = discord.Embed(description="What is your clan requirements? Please make sure that your clan requirements "
                                                      "shouldn't exceed 100 Characters.", color=fetch_data)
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
                            await self.bot.db.execute("INSERT INTO clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, requirements)"
                                "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", m.guild.name, m.guild.id, m.channel.name, m.channel.id,
                                m.id, clan.name, clan.tag, message.content)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                    elif message.content.lower() == 'no':
                        a = await embed_update(clan, None)
                        m = await ctx.send(embed=a)
                        await self.bot.db.execute("INSERT INTO clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, requirements)"
                            "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                            m.id, clan.name, clan.tag, None)
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                    else:
                        await ctx.send(embed=discord.Embed(description="I didn't expected this response..Please only reply with "
                                                                       "`Yes/yes or No/no`. Please run the command again!",
                                                           color=error_colour))
                else:
                    await ctx.send(embed=clan_check)
            else:
                clan_check = await start_log.clan_verification(self, ctx, clan)
                if clan_check is True:
                    def check(abc):
                        return abc.author.id == ctx.author.id and abc.channel == ctx.channel
                    await ctx.send(embed=discord.Embed(description="Do you want to add any Requirements in your clan embed message? "
                                                                   "Please only reply with `Yes/yes or No/no`.", color=fetch_data))
                    try:
                        message = await self.bot.wait_for("message", check=check, timeout=120.0)
                    except asyncio.TimeoutError:
                        e = discord.Embed(description="You took too long! Please run the command again", color=error_colour)
                        return await ctx.send(embed=e)
                    if message.content.lower() == 'yes':
                        e = discord.Embed(
                            description="What is your clan requirements? Please make sure that your clan requirements "
                                        "shouldn't exceed 100 Characters.", color=fetch_data)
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
                            if None in [n[0] for n in query]:
                                a = await embed_update(clan, message.content)
                                m = await ctx.send(embed=a)
                                query_update = "UPDATE clanmessage SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5, requirements=$6 WHERE clan_tag=$7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, message.content,
                                                          clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                            else:
                                if ctx.channel.id in [n[0] for n in query]:
                                    await ctx.message.delete()
                                    await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan embed'), delete_after=10)
                                else:
                                    try:
                                        await self.bot.get_channel(*[n[0] for n in query]).send(embed=self.stop_message(clan, ctx, [n[0] for n in query][0], 'Clan embed'))
                                    except AttributeError:
                                        pass
                                    a = await embed_update(clan, message.content)
                                    m = await ctx.send(embed=a)
                                    query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements = $6 WHERE clan_tag = $7"
                                    await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                              ctx.channel.id, m.id, message.content,
                                                              clan_tag)
                                    await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                    elif message.content.lower() == 'no':
                        if None in [n[0] for n in query]:
                            a = await embed_update(clan, None)
                            m = await ctx.send(embed=a)
                            query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements = $7 WHERE clan_tag = $6"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag, None)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                        else:
                            if ctx.channel.id in [n[0] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan embed'),
                                               delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[0] for n in query]).send(embed=self.stop_message(clan, ctx, [n[0] for n in query][0], 'Clan embed'))
                                except AttributeError:
                                    pass
                                a = await embed_update(clan, None)
                                m = await ctx.send(embed=a)
                                query_update = "UPDATE clanmessage SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, requirements=$7 WHERE clan_tag = $6"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag, None)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                    else:
                        await ctx.send(embed=discord.Embed(description="I didn't expected this response..Please only reply with `Yes/yes or No/no`. Please run the command again!", color=error_colour))
                else:
                    await ctx.send(embed=clan_check)

    @start.command()
    async def clanlog(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag LIKE $1", clan_tag)
            if ctx.channel.id in [n[0] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan log'))
            else:
                if not query:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        self.bot.clan_member_logs_tags.append(clan_tag)
                        await self.bot.db.execute("INSERT INTO clan_member_log (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)"
                                                  "VALUES ($1, $2, $3, $4, $5, $6)", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name, clan_tag)
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan log', 1))
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[0] for n in query]:
                            query_update = "UPDATE clan_member_log SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                      ctx.channel.id, clan_tag)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan log', 1))
                        else:
                            if ctx.channel.id in [n[0] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan log'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[0] for n in query]).send(embed=self.stop_message(clan, ctx, [n[0] for n in query][0], 'Clan log'))
                                except AttributeError:
                                    pass
                                query_update = "UPDATE clan_member_log SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4 WHERE clan_tag = $5"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan log', 1))
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def lastonline(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_last_online_board WHERE clan_tag LIKE $1", clan_tag)
            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan last online board'), delete_after=10)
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
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan last online board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[1] for n in query]:
                            data = await self.last_online_message(self, clan_tag)
                            m = await ctx.send(embed=data)
                            query_update = "UPDATE clan_last_online_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag=$6"
                            await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan last online board', 0), delete_after=10)
                        else:
                            if ctx.channel.id in [n[1] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan last online board'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan last online board'))
                                except AttributeError:
                                    pass
                                data = await self.last_online_message(self, clan_tag)
                                m = await ctx.send(embed=data)
                                query_update = "UPDATE clan_last_online_board SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4, message_id=$5 WHERE clan_tag = $6"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan last online board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def trophies(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_trophies_board WHERE clan_tag LIKE $1", clan_tag)
            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan trophies board'), delete_after=10)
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
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan trophies board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[1] for n in query]:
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
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan trophies board', 0), delete_after=10)
                        else:
                            if ctx.channel.id in [n[1] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan trophies board'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan trophies boar'))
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
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan trophies board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def donationboard(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_donation_board WHERE clan_tag LIKE $1", clan_tag)
            try:
                clan = await self.bot.coc.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan donation board'), delete_after=10)
            else:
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
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan embed', 0), delete_after=10)
                        else:
                            donation_message = await donation_board(clan)
                            msg_1 = await ctx.send(embed=donation_message[0])
                            msg_2 = await ctx.send(embed=donation_message[1])
                            await self.bot.db.execute(
                                "INSERT INTO clan_donation_board (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, message_id_2)"
                                "VALUES($1, $2, $3, $4, $5, $6, $7, $8)", ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                ctx.channel.id, msg_1.id, clan.name, clan.tag, msg_2.id)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan donation board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[1] for n in query]:
                            if clan.member_count <= 30:
                                donation_message = await donation_board(clan)
                                msg_1 = await ctx.send(embed=donation_message[0])
                                msg_2 = None
                                query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                          msg_1.id, msg_2, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan donation board', 0), delete_after=10)
                            else:
                                donation_message = await donation_board(clan)
                                msg_1 = await ctx.send(embed=donation_message[0])
                                msg_2 = await ctx.send(embed=donation_message[1])
                                query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                          msg_1.id, msg_2.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan donation board', 0), delete_after=10)
                        else:
                            if ctx.channel.id in [n[1] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 1, clan, 'Clan donation board'),
                                               delete_after=10)
                            elif clan.member_count <= 30:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan donation board'))
                                except AttributeError:
                                    pass
                                donation_message = await donation_board(clan)
                                msg_1 = await ctx.send(embed=donation_message[0])
                                msg_2 = None
                                query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                          msg_1.id, msg_2, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan donation board', 0), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(
                                        embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan donation board'))
                                except AttributeError:
                                    pass
                                donation_message = await donation_board(clan)
                                msg_1 = await ctx.send(embed=donation_message[0])
                                msg_2 = await ctx.send(embed=donation_message[1])
                                query_update = "UPDATE clan_donation_board SET guild_name = $1, guild_id = $2, channel_name = $3, channel_id = $4, message_id = $5, message_id_2 = $6 WHERE clan_tag = $7"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                          msg_1.id, msg_2.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan donation board', 0), delete_after=10)
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def cgboard(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_cg_board WHERE clan_tag LIKE $1", clan_tag)
            try:
                clan = await self.bot.coc_events_imp.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan games board'), delete_after=10)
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
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan games board', 1))
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[1] for n in query]:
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

                            await ctx.send(embed=self.start_message(ctx, clan, 'clan games board', 1))
                        else:
                            if ctx.channel.id in [n[1] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan games board'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(
                                        embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan games board'))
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
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan games board', 1))
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def warfeed(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return

            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_war_feed WHERE clan_tag LIKE $1", clan_tag)
            try:
                clan = await self.bot.coc_events_imp.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return

            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan war feed'), delete_after=10)
            else:
                if not query:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if clan.public_war_log is False:
                            await self.bot.db.execute("""INSERT INTO clan_war_feed (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)VALUES
                                                             ($1, $2, $3, $4, $5, $6)""", ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name,
                                                      clan.tag)
                            await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 2))
                        else:
                            await self.bot.db.execute("""INSERT INTO clan_war_feed (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag)VALUES
                                                                                     ($1, $2, $3, $4, $5, $6)""",
                                                      ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                                      clan.name, clan.tag)
                            await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 1))
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[1] for n in query]:
                            if clan.public_war_log is False:
                                query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                          ctx.channel.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 2))
                            else:
                                query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                          ctx.channel.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 1))
                        else:
                            if ctx.channel.id in [n[1] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan war feed'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[1] for n in query]).send(
                                        embed=self.stop_message(clan, ctx, [n[1] for n in query][0], 'Clan war feed'))
                                except AttributeError:
                                    pass
                                if clan.public_war_log is False:
                                    query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                    await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                              ctx.channel.id, clan_tag)
                                    await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 2))
                                else:
                                    query_update = "UPDATE clan_war_feed SET guild_name=$1, guild_id=$2, channel_name=$3, channel_id=$4 WHERE clan_tag=$5"
                                    await self.bot.db.execute(query_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                                              ctx.channel.id, clan_tag)
                                    await ctx.send(embed=self.start_message(ctx, clan, "clan war feed", 1))
                    else:
                        await ctx.send(embed=clan_check)

    @start.command()
    async def donation(self, ctx, clan_tag=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=error_colour)
            await ctx.send(embed=embed)
        else:
            if not clan_tag:
                await ctx.send(embed=self.tag_error())
                return

            clan_tag = coc.utils.correct_tag(clan_tag)
            if not utils.is_valid_tag(clan_tag):
                await ctx.send(embed=self.proper_tag_error())
                return
            query = await self.bot.db.fetch("SELECT clan_tag, channel_id FROM clan_donation_logs WHERE clan_tag LIKE $1",
                                            clan_tag)
            try:
                clan = await self.bot.coc_events_imp.get_clan(clan_tag)
            except coc.NotFound:
                await ctx.send(embed=self.error_not_found())
                return
            if ctx.channel.id in [n[1] for n in query]:
                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan donation log'), delete_after=10)
            else:
                if not query:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        await self.bot.db.execute("""INSERT INTO clan_donation_logs (guild_id, channel_id, toggle, type, 
                        clan_tag, clan_name, detailed) VALUES ($1, $2, $3, $4, $5, $6, $7)""", ctx.guild.id,
                                                  ctx.channel.id, True, 'donation', clan.tag, clan.name, 'detailed')
                        await ctx.send(embed=self.start_message(ctx, clan, 'clan donation log', 1))
                    else:
                        await ctx.send(embed=clan_check)
                else:
                    clan_check = await start_log.clan_verification(self, ctx, clan)
                    if clan_check is True:
                        if None in [n[0] for n in query]:
                            query_update = "UPDATE clan_donation_logs SET guild_id = $1, channel_id = $2 WHERE clan_tag = $3"
                            await self.bot.db.execute(query_update, ctx.guild.id, ctx.channel.id, clan_tag)
                            await ctx.send(embed=self.start_message(ctx, clan, 'clan donation log', 1))
                        else:
                            if ctx.channel.id in [n[0] for n in query]:
                                await ctx.message.delete()
                                await ctx.send(embed=self.already_running_error(ctx, 0, clan, 'Clan donation log'), delete_after=10)
                            else:
                                try:
                                    await self.bot.get_channel(*[n[0] for n in query]).send(embed=self.stop_message(clan, ctx, [n[0] for n in query][0], 'Clan donation log'))
                                except AttributeError:
                                    pass
                                query_update = "UPDATE clan_member_log SET guild_id = $1, channel_id = $2 WHERE clan_tag = $3"
                                await self.bot.db.execute(query_update, ctx.guild.id, ctx.channel.id, clan_tag)
                                await ctx.send(embed=self.start_message(ctx, clan, 'clan donation log', 1))
                    else:
                        await ctx.send(embed=clan_check)


def setup(bot):
    bot.add_cog(start_log(bot))