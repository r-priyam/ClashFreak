import asyncio
import random
from datetime import datetime

import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils import checks
from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import labels
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.tasks_helper import embed_update, donation_board, super_troops_board
from cogs.utils.time_danny import human_timedelta


class SetupStart(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.current_queue = dict()

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=0xFF3333)
            await ctx.send(embed=embed)
            return False
        return True

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.MissingRequiredArgument):
            embed = ctx.error_helper.error_embed(description=f"**Clan Tag is a required argument which is missing. "
                                                             f"Please provide the Clan Tag!**\n**Correct way - "
                                                             f"{ctx.prefix}{ctx.command.qualified_name} #ClanTag**")
            await ctx.send(embed=embed)
        if isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(str(error))
        if isinstance(error, commands.CheckFailure):
            return await ctx.send(str(error))
        if isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        elif isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(f"**{str(error)}**")
        elif isinstance(error, coc.HTTPException):
            return await ctx.send(f"COC API returned {error.message}. "
                                  f"If this continues then please join the support server!")
        else:
            await custom_error_handler(ctx, exception)

    @staticmethod
    async def proper_tag_error(ctx):
        embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
        embed.description = "Looks like clan tag is invalid? Provide me the correct tag please!"
        await ctx.send(embed=embed)

    @staticmethod
    async def error_not_found(ctx):
        embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
        embed.description = "No clan found, Please check your tag!"
        await ctx.send(embed=embed)

    @staticmethod
    async def already_running_error(ctx, check: int, clan, detail):
        if check == 1:
            embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"{detail} is already running in {ctx.channel.mention}. If you have deleted it by " \
                                f"mistake then first stop it and then start it again. This message will be " \
                                f"automatically deleted after 10 Seconds"
            embed.set_thumbnail(url=clan.badge.small)
            await ctx.send(embed=embed, delete_after=10.0)
        else:
            embed = discord.Embed(colour=ctx.red, timestamp=datetime.utcnow())
            embed.title = clan.name
            embed.url = clan.share_link
            embed.description = f"{detail} is already running in {ctx.channel.mention}. " \
                                f"This message will be automatically deleted after 10 Seconds"
            embed.set_thumbnail(url=clan.badge.small)
            await ctx.send(embed=embed, delete_after=10.0)

    @staticmethod
    async def start_message(ctx, clan, automation_type, update_time):
        embed = discord.Embed(colour=ctx.green, timestamp=datetime.utcnow())
        embed.title = clan.name
        embed.url = clan.share_link
        embed.add_field(name='Type', value=automation_type, inline=False)
        embed.add_field(name='Channel', value=ctx.channel.mention, inline=False)
        embed.add_field(name='Update Time', value=update_time, inline=False)
        embed.add_field(name='Enabled?', value=f"True <:green:770283297422835722>", inline=False)
        if automation_type in ['Clan Embed', 'Clan Last Online Board', 'Clan Trophies Board', 'Clan Donation Board',
                               'Clan Super Troops Board']:
            embed.add_field(name='**Note**',
                            value="*You can delete this confirmation message\nbut please don't delete the **Board "
                                  "Message**.*")
        if automation_type == 'Clan War Feed':
            if clan.public_war_log is False:
                embed.add_field(name='Important Note',
                                value="Clan War Log is Private. **Normal War Updates won't be posted**.\n"
                                      "CWL War Updates will be posted when it will start.",
                                inline=False)

        embed.set_thumbnail(url=clan.badge.small)
        await ctx.send(embed=embed)

    @staticmethod
    async def embed_message(clan, current_labels, emoji, verification_label):
        lab = ""
        for x in current_labels:
            lab += f"{labels[x]} {x}\n"
        e = discord.Embed(title='Clan Verification',
                          description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                      f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set"
                                      f" it to {emoji} **{verification_label}** to verify your clan. *If you have"
                                      f" done this already then please wait for at least **2 minutes before** "
                                      f"running any start command again*. **This is a one time process to "
                                      f"verify that you are the Leader or Co-leader of a clan.**\n\n**You can "
                                      f"change the *Clan Labels* after verification!** 😃\n\n"
                                      f"**NOTE** - You can also verify the Process by Adding Your Account to the bot. "
                                      f"If your account is a Leader/Co-leader in *{clan.name}* then just add your account "
                                      f"to the bot by running `+add base PlayerTag` and then run the any start command again to verify!",
                          timestamp=datetime.utcnow())
        e.set_thumbnail(url=clan.badge.url)
        return e

    async def verification_helper(self, ctx, clan):
        total_labels = ["Clan Wars", "Clan War League", "Trophy Pushing", "Friendly Wars", "Clan Games",
                        "Builder Base",
                        "Base Designing", "International", "Farming", "Donations", "Friendly",
                        "Talkative", "Underdog",
                        "Relaxed", "Competitive", "Newbie Friendly"]
        query = "SELECT guild_id, label, state FROM clan_ver_conf WHERE clan_tag = $1"
        fetch = await ctx.db.fetchrow(query, clan.tag)

        clan_labels = []
        for label in clan.labels:
            clan_labels.append(label.name)
        raw_labels = [label.name for label in clan.labels]
        remaining_labels = [x for x in total_labels + clan_labels if x not in total_labels or x not in clan_labels]
        verification_label = random.choice(remaining_labels)
        emoji = labels[verification_label]

        if not fetch:
            query = """INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state, label) 
                                               VALUES ($1, $2, $3, $4, $5, $6)"""
            await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag, False,
                                 verification_label)
            self.bot.dispatch('verification_request', ctx, clan, raw_labels, verification_label)
            return await self.embed_message(clan, raw_labels, emoji, verification_label)
        else:
            label_emoji = ""
            guild_id = fetch["guild_id"]
            label = fetch["label"]
            state = fetch["state"]
            if label is not None:
                label_emoji = labels[label]

            if guild_id == ctx.guild.id:
                if state is True:
                    return True
                else:
                    if label in clan_labels:
                        query = """UPDATE clan_ver_conf SET guild_name = $1, guild_id = $2, clan_name = $3, 
                                        clan_tag = $4, state = $5, label = $6 WHERE clan_tag = $7"""
                        await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag,
                                             True, None, clan.tag)
                        self.bot.dispatch('verification_completion', ctx, clan, raw_labels, label)
                        return True
                    else:
                        return await self.embed_message(clan, raw_labels, label_emoji, label)
            else:
                if label is None:
                    query = """UPDATE clan_ver_conf SET label = $1 WHERE clan_tag = $2"""
                    await ctx.db.execute(query, verification_label, clan.tag)
                    self.bot.dispatch('verification_request', ctx, clan, raw_labels, verification_label)
                    return await self.embed_message(clan, raw_labels, emoji, verification_label)
                else:
                    if label in clan_labels:
                        query = """UPDATE clan_ver_conf SET guild_name = $1, guild_id = $2, clan_name = $3, 
                                        clan_tag = $4, state = $5, label = $6 WHERE clan_tag = $7"""
                        await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag,
                                             True, None, clan.tag)
                        self.bot.dispatch('verification_completion', ctx, clan, raw_labels, label)
                        return True
                    else:
                        return await self.embed_message(clan, raw_labels, label_emoji, label)

    async def clan_verification(self, ctx, clan):
        if clan.member_count == 0:
            embed = discord.Embed(title="Error",
                                  description=f"Looks like clan {clan.name} has 0 member? Cross check your Clan Tag!")
            return embed

        elif ctx.author.id in [554882868091027456, 753235286066200596]:
            return True
        else:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            if not fetch:
                return await self.verification_helper(ctx, clan)
            else:
                async for player in self.bot.coc_events_imp.get_players([n[0] for n in fetch], update_cache=False):
                    if clan.tag == player.clan.tag:
                        if str(player.role) in ['Leader', 'Co-Leader']:
                            query = """INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state, label) 
                                               VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT(clan_tag) DO UPDATE set guild_name = $1,
                                               guild_id = $2, clan_name = $3, clan_tag = $4, state = $5"""
                            await self.bot.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag, True,
                                                      None)
                            self.bot.dispatch('verification_completion_player', ctx, clan, player)
                            return True
                        else:
                            await self.verification_helper(ctx, clan)
                    else:
                        await self.verification_helper(ctx, clan)

    @staticmethod
    async def last_online_message(self, clan_tag):
        clan = await self.bot.coc.get_clan(clan_tag)
        to_insert = []
        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x (clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT)
                   ON CONFLICT (player_tag) DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag,
                   player_name = excluded.player_name
                """

        async for player in clan.get_detailed_members():
            to_insert.append({'clan_name': player.clan.name,
                              'clan_tag': player.clan.tag,
                              'player_name': player.name,
                              'player_tag': player.tag,
                              })
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_insert)
        data_to_send = ''
        data_not_avail = ''
        query = await self.bot.db.fetch(
            "SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 AND "
            "last_updated IS NOT NULL", clan_tag)

        data = {[n[0] for n in query][i]: [n[1] for n in query][i] for i in range(len([n[0] for n in query]))}
        try:
            sorted_tuples = sorted(data.items(), key=lambda i: i[1], reverse=True)
            sorted_dict = {k: v for k, v in sorted_tuples}
        except TypeError:
            sorted_tuples = data.items()
            sorted_dict = {k: v for k, v in sorted_tuples}
        for idx, (i, j) in enumerate(sorted_dict.items()):
            val = f"{human_timedelta(j, accuracy=2, brief=True, suffix=False)}"
            data_to_send += f"{idx + 1:<3} {val:<11} {i}\n"

        query_not_avail = await self.bot.db.fetch("SELECT player_name, last_updated FROM last_online_data WHERE "
                                                  "clan_tag=$1 AND last_updated IS NULL", clan_tag)

        data_two = {[n[0] for n in query_not_avail][i]: [n[1] for n in query_not_avail][i] for i in
                    range(len([n[0] for n in query_not_avail]))}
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
                description=f"```#  Last Online  In Game Name\n{data_to_send}\nNo Activity recorded yet -\n"
                            f"{data_not_avail}```",
                colour=colour, timestamp=datetime.utcnow())
            e.set_author(name=clan.name, icon_url=clan.badge.url)
        return e

    @commands.group()
    @commands.cooldown(3, 5, commands.BucketType.user)
    async def start(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {ctx.prefix}start are -\n",
                              description=f"**Type**\n"
                                          f"• `{ctx.prefix}start embed #CLANTAG           `\n"
                                          f"• `{ctx.prefix}start boost #CLANTAG           `\n"
                                          f"• `{ctx.prefix}start clanlog #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start cgboard #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start warfeed #CLANTAG         `\n"
                                          f"• `{ctx.prefix}start donation #CLANTAG        `\n"
                                          f"• `{ctx.prefix}start lastonline #CLANTAG      `\n"
                                          f"• `{ctx.prefix}start donationboard #CLANTAG   `\n\n"
                                          f"Run **{ctx.prefix}help setup** for more help.",
                              colour=0x00afff)
            await ctx.send(embed=e)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def embed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await self.bot.db.fetch("SELECT channel_id FROM clanmessage WHERE clan_tag = $1 AND toggle IS TRUE",
                                        clan_tag)
        to_update = """INSERT INTO clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name,
                       clan_tag, requirements, toggle) VALUES($1, $2, $3, $4, $5, $6, $7, $8, $9) ON CONFLICT (clan_tag)
                        DO UPDATE SET guild_name = $1,
                           guild_id = $2,
                           channel_name = $3,
                           channel_id = $4,
                           message_id = $5,
                           clan_name = $6,
                           clan_tag = $7,
                           requirements = $8,
                           toggle = $9
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 1, clan, 'Clan embed')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            def check(abc):
                return abc.author.id == ctx.author.id and abc.channel == ctx.channel

            await ctx.send("Do you want to add any Requirements in your Clan embed message?\n"
                           "Please only reply with `Yes/yes or No/no`. You have 2 minutes!")
            try:
                message = await self.bot.wait_for("message", check=check, timeout=120.0)
            except asyncio.TimeoutError:
                return await ctx.send("You took too long to answer! Please run the command again.")

            if message.content.lower() == 'yes':
                await ctx.send("What is your clan requirements? Please make sure that your clan requirements shouldn't "
                               "exceed 100 characters. **You have 2 Minutes**")
                try:
                    message = await self.bot.wait_for("message", check=check, timeout=120.0)
                except asyncio.TimeoutError:
                    return await ctx.send(
                        "You took too long to provide ne your Clan Requirements! Please run the command "
                        "again.")
                if len(message.content) > 100:
                    return await ctx.send(
                        f"Your Clan Requirements total length is exceeding 100. It's {len(message.content)} "
                        f"at the moment.\nPlease run the command again and make sure that it shouldn't "
                        f"cross *100 length*. Thank you :smiley:")
                else:
                    data = await embed_update(clan, message.content)
                    msg = await ctx.send(embed=data)
                    await self.bot.db.execute(to_update, msg.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                              msg.id,
                                              clan.name, clan.tag, message.content, True)
                    await self.start_message(ctx, clan, 'Clan Embed', 'Per 1 Hour')
            elif message.content.lower() == 'no':
                a = await embed_update(clan, None)
                m = await ctx.send(embed=a)
                await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, m.id,
                                     clan.name, clan.tag, None, True)
                await self.start_message(ctx, clan, 'Clan Embed', 'Per 1 Hour')
            else:
                return await ctx.send("I didn't expected this response..! Only reply with "
                                      "`Yes/yes or No/no`. Please run the command again!")
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def clanlog(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag = $1", clan_tag)
        to_update = """INSERT INTO clan_member_log (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag) 
                       VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_name = $1,
                       guild_id = $2, channel_name = $3, channel_id = $4, clan_name = $5, clan_tag = $6
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 0, clan, 'Clan log')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            if clan_tag not in self.bot.clan_member_logs_tags:
                self.bot.clan_member_logs_tags.append(clan_tag)
            await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name,
                                 clan_tag)
            await self.start_message(ctx, clan, 'Clan Member Logs', 'Maximum 3 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def lastonline(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_last_online_board WHERE clan_tag = $1", clan_tag)
        to_update = """INSERT INTO clan_last_online_board (guild_name, guild_id, channel_name, channel_id, clan_name, 
                       clan_tag, message_id) VALUES ($1, $2, $3, $4, $5, $6, $7) ON CONFLICT (clan_tag) DO UPDATE 
                       SET guild_name = $1,
                           guild_id = $2,
                           channel_name = $3,
                           channel_id = $4,
                           clan_name = $5,
                           clan_tag = $6,
                           message_id = $7
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 1, clan, 'Clan last online board')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            data = await self.last_online_message(self, clan_tag)
            m = await ctx.send(embed=data)
            if clan_tag not in self.bot.last_online_tags:
                self.bot.last_online_tags.append(clan_tag)
            await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name,
                                 clan_tag, m.id)
            await self.start_message(ctx, clan, 'Clan Last Online Board', 'Per 30 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def trophies(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_trophies_board WHERE clan_tag = $1", clan_tag)
        to_update = """INSERT INTO clan_trophies_board (guild_name, guild_id, channel_name, channel_id, clan_name, 
                       clan_tag, message_id) VALUES ($1, $2, $3, $4, $5, $6, $7) ON CONFLICT (clan_tag) DO UPDATE 
                       SET guild_name = $1,
                           guild_id = $2,
                           channel_name = $3,
                           channel_id = $4,
                           clan_name = $5,
                           clan_tag = $6,
                           message_id = $7
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 1, clan, 'Clan trophies board')

        clan_check = await self.clan_verification(ctx, clan)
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
            await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                 clan.name, clan_tag, m.id)
            await self.start_message(ctx, clan, 'Clan Trophies Board', 'Per 30 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def donationboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_donation_board WHERE clan_tag = $1", clan_tag)
        to_update = """INSERT INTO clan_donation_board (guild_name, guild_id, channel_name, channel_id, message_id, 
                       clan_name, clan_tag, message_id_2) VALUES($1, $2, $3, $4, $5, $6, $7, $8) ON CONFLICT (clan_tag) 
                       DO UPDATE SET guild_name = $1,
                                     guild_id = $2,
                                     channel_name = $3,
                                     channel_id = $4,
                                     message_id = $5,
                                     clan_name = $6,
                                     clan_tag = $7,
                                     message_id_2 = $8
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 1, clan, 'Clan donation board')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            if clan.member_count <= 30:
                donation_message = await donation_board(self, clan)
                msg_1 = await ctx.send(embed=donation_message[0])
                await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                     msg_1.id, clan.name, clan.tag, None)
            else:
                donation_message = await donation_board(self, clan)
                msg_1 = await ctx.send(embed=donation_message[0])
                msg_2 = await ctx.send(embed=donation_message[1])
                await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name,
                                     ctx.channel.id, msg_1.id, clan.name, clan.tag, msg_2.id)
            await self.start_message(ctx, clan, 'Clan Donation Board', 'Per 1 Hour')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def cgboard(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_cg_board WHERE clan_tag = $1", clan_tag)
        query_clan_games = """INSERT INTO clan_games_points (player_name, player_tag, cg_point, clan_name, clan_tag)
                              SELECT x.player_name, x.player_tag, x.cg_points, x.clan_name, x.clan_tag FROM 
                              jsonb_to_recordset($1::jsonb) AS x (player_name TEXT, player_tag TEXT, cg_points BIGINT,
                              clan_name TEXT, clan_tag TEXT) ON CONFLICT (player_tag) DO UPDATE SET cg_point = 
                              excluded.cg_point, clan_name = excluded.clan_name, clan_tag = excluded.clan_tag
                            """

        to_update = """INSERT INTO clan_cg_board (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag) 
                       VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_name = $1,
                       guild_id = $2, channel_name = $3, channel_id = $4, clan_name = $5, clan_tag = $6
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 0, clan, 'Clan games board')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            to_insert = []
            async for player in clan.get_detailed_members():
                to_insert.append({'player_name': player.name,
                                  'player_tag': player.tag,
                                  'cg_points': player.get_achievement("Games Champion").value,
                                  'clan_name': player.clan.name,
                                  'clan_tag': player.clan.tag
                                  })
                await asyncio.sleep(0.01)
            await ctx.db.execute(query_clan_games, to_insert)
            if clan_tag not in self.bot.clan_games_tags:
                self.bot.clan_games_tags.append(clan_tag)
            await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id, clan.name,
                                 clan_tag)
            await self.start_message(ctx, clan, 'Clan Games Board', 'Per 30 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def warfeed(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)
        query = await ctx.db.fetch("SELECT channel_id FROM clan_war_feed WHERE clan_tag LIKE $1", clan_tag)
        to_update = """INSERT INTO clan_war_feed (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag) 
                       VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_name = $1,
                       guild_id = $2, channel_name = $3, channel_id = $4, clan_name = $5, clan_tag = $6"""

        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 0, clan, 'Clan war feed')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            await ctx.db.execute(to_update, ctx.guild.name, ctx.guild.id, ctx.channel.name, ctx.channel.id,
                                 clan.name, clan.tag)
            await self.start_message(ctx, clan, "Clan War Feed", 'Per 30 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def donation(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc_events_imp.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch("SELECT channel_id FROM clan_donation_logs WHERE clan_tag = $1", clan_tag)
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 0, clan, 'Clan donation log')

        clan_check = await self.clan_verification(ctx, clan)
        to_update = """INSERT INTO clan_donation_logs (guild_id, channel_id, toggle, type, clan_tag, clan_name, 
                       detailed) VALUES ($1, $2, $3, $4, $5, $6, $7) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = $1,
                       channel_id = $2, toggle = $3, type = $4, clan_tag = $5, clan_name = $6, detailed = $7"""
        if clan_check is True:
            await ctx.db.execute(to_update, ctx.guild.id, ctx.channel.id, True, 'donation', clan.tag, clan.name,
                                 'detailed')
            if clan_tag not in self.bot.clan_donation_tags:
                self.bot.clan_donation_tags.append(clan_tag)
            await self.start_message(ctx, clan, 'Clan Donation Logs', 'Maximum 3 Minutes')
        else:
            await ctx.send(embed=clan_check)

    @start.command()
    @checks.manage_guild()
    @checks.start_required_perms()
    async def boost(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            return await self.proper_tag_error(ctx)
        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            return await self.error_not_found(ctx)

        query = await ctx.db.fetch(
            "SELECT channel_id FROM clan_super_troops_board WHERE clan_tag = $1 AND toggle IS TRUE", clan_tag)
        to_update = """INSERT INTO clan_super_troops_board (guild_id, channel_id, clan_tag, message_id, toggle) VALUES 
                      ($1, $2, $3, $4, $5) ON CONFLICT (clan_tag) DO UPDATE 
                           SET guild_id = $1,
                               channel_id = $2,
                               clan_tag = $3,
                               message_id = $4,
                               toggle = TRUE
                    """
        if ctx.channel.id in [n[0] for n in query]:
            return await self.already_running_error(ctx, 1, clan, 'Clan Super Troops board')

        clan_check = await self.clan_verification(ctx, clan)
        if clan_check is True:
            data = await super_troops_board(clan)
            m = await ctx.send(embed=data)
            await ctx.db.execute(to_update, ctx.guild.id, ctx.channel.id, clan.tag, m.id, True)
            await self.start_message(ctx, clan, 'Clan Super Troops Board', 'Per 2 Hours')
        else:
            await ctx.send(embed=clan_check)


def setup(bot):
    bot.add_cog(SetupStart(bot))
