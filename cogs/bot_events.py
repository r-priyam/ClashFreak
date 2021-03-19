import coc
import pytz
import discord
from datetime import datetime
from collections import Counter
from discord.ext import commands, tasks
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.time_danny import human_timedelta


class BotEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.maintenance = False
        bot.clan_embed_sync = datetime.utcnow()
        bot.clan_donation_board = datetime.utcnow()
        bot.war_feed_sync = datetime.utcnow()
        bot.last_online_sync = datetime.utcnow()
        self._message = ' Road to 150 Servers ☘, Feel free to share!'
        self.tags_updater.start()
        self.stat.start()
        self.bot.scheduler.add_job(self.set, CronTrigger(minute='10'))
        self.bot.coc_events.add_events(self.on_maintenance)
        self.bot.coc_events.add_events(self.on_maintenance_completion)
        self.bot.scheduler.add_job(self.unload_cog_games, CronTrigger(day="28", hour='15', minute='00', timezone=pytz.timezone("Asia/Kolkata")))

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_maintenance,
                                          self.on_maintenance_completion)
        self.tags_updater.cancel()
        self.bot.scheduler.remove_job(self.set)
        self.bot.scheduler.remove_job(self.unload_cog_games)

    async def unload_cog_games(self):
        self.bot.unload_extension("cogs.games")
        print(f"Unloaded clan games cog. {datetime.now(pytz.timezone('Asia/Kolkata'))}")

    @tasks.loop(seconds=5)
    async def tags_updater(self):
        await self.bot.wait_until_ready()
        self.bot.coc_events.add_clan_updates(*self.bot.clan_member_logs_tags)
        self.bot.coc_last_online.add_clan_updates(*self.bot.last_online_tags)

    @tasks.loop(minutes=20)
    async def stat(self):
        await self.bot.wait_until_ready()
        players = await self.bot.db.fetch("SELECT tag FROM players")
        clans = await self.bot.db.fetch("SELECT tag FROM clans")
        embeds = await self.bot.db.fetch("SELECT clan_tag FROM clanmessage WHERE channel_id IS NOT NULL")
        donation_boards = await self.bot.db.fetch(
            "SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL")
        war_feeds = await self.bot.db.fetch("SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL")

        last_synced = f"<:01:813801187727245422> Clan Embed - {human_timedelta(self.bot.clan_embed_sync, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:02:813801187992141824> Clan Donation Board - {human_timedelta(self.bot.clan_donation_board, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:03:813801187882172466> Clan War Feed - {human_timedelta(self.bot.war_feed_sync, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:04:813801188809375764> Clan Last Online Board - {human_timedelta(self.bot.last_online_sync, accuracy=None, brief=False, suffix=False)}"

        count_stats = f"<:01:813801187727245422> Total Players Account Linked - {len([n[0] for n in players])}\n" \
                      f"<:02:813801187992141824> Total Clans Linked - {len([n[0] for n in clans])}\n" \
                      f"<:03:813801187882172466> Total Clan Embeds - {len([n[0] for n in embeds])}\n" \
                      f"<:04:813801188809375764> Total Clan Member Logs - {len(self.bot.clan_member_logs_tags)}\n" \
                      f"<:05:813801189417156638> Total Clan Donation Boards - {len([n[0] for n in donation_boards])}\n" \
                      f"<:06:813801188810162187> Total Clan Games Board - {len(self.bot.clan_games_tags)}\n" \
                      f"<:07:813801189622939648> Total War Feeds - {len([n[0] for n in war_feeds])}\n" \
                      f"<:08:813801189401034812> Total Last Online Boards - {len(self.bot.last_online_tags)}"

        embed = discord.Embed(colour=0x7289da, timestamp=datetime.utcnow())
        embed.add_field(name="Sync Stats", value=last_synced, inline=False)
        embed.add_field(name="Count Stats", value=count_stats, inline=False)
        embed.set_footer(text="Last Updated")
        channel = self.bot.get_channel(822354981721210910)
        message = await channel.fetch_message(822365050353352704)
        await message.edit(embed=embed)

    @property
    def message(self):
        return self._message

    @message.setter
    def message(self, value):
        if value.split(" ")[0] not in ("playing", "watching", "listening", "streaming"):
            raise ValueError("Invalid activity type.")

        self._message = value

    async def set(self):
        _type, _name = self.message.split(" ", maxsplit=1)
        await self.bot.change_presence(activity=discord.Activity(name=_name, type=getattr(discord.ActivityType, _type, discord.ActivityType.playing)))

    @commands.is_owner()
    @commands.command(name="activity")
    async def set_activity_message(self, ctx, *, text: str):
        self.message = text
        await self.set()
        await ctx.send(embed=discord.Embed(description='Success!'))

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        if guild.id in self.bot.blacklisted_guilds:
            if guild.system_channel:
                try:
                    await guild.system_channel.send("Your server is banned from the bot for because of whatever reason(s)."
                                                    " If you think that it was a mistake then please contact the owner at Support "
                                                    "server, Thank you. **Support Server - https://discord.gg/VmK3hQmysq**")
                    await guild.leave()
                    return
                except (discord.Forbidden, discord.HTTPException):
                    await guild.leave()
            for c in guild.channels:
                if not isinstance(c, discord.TextChannel):
                    continue
                if c.permissions_for(c.guild.get_member(self.bot.user.id)).send_messages:
                    try:
                        await c.send("Your server is banned from the bot for because of whatever reason(s)."
                                                    " If you think that it was a mistake then please contact the owner at Support "
                                                    "server, Thank you. **Support Server - https://discord.gg/VmK3hQmysq**")
                        await guild.leave()
                    except (discord.Forbidden, discord.HTTPException):
                        await guild.leave()
                    return
        e = discord.Embed(title='Joined Guild', color=0x99ff66)
        e.add_field(name='Name', value=guild.name)
        e.add_field(name='ID', value=guild.id)
        e.add_field(name='Owner', value=f'{guild.owner} (ID: {guild.owner and guild.owner.id})')

        bots = sum(m.bot for m in guild.members)
        total = guild.member_count
        online = sum(m.status is discord.Status.online for m in guild.members)
        e.add_field(name='Members', value=str(total))
        e.add_field(name='Bots', value=f'{bots} ({bots / total:.2%})')
        e.add_field(name='Online', value=f'{online} ({online / total:.2%})')

        if guild.icon:
            e.set_thumbnail(url=guild.icon_url)
        await self.bot.get_channel(786606908613984296).send(embed=e)

        e = discord.Embed(description=f"Hello there 👋! I am Clash Freak, Thanks for giving me a small place in your Server 😃\n"
                                      f"• My prefix is `+` You can change the prefix with `+prefix`\n"
                                      f"• Help Command is `+help`\n"
                                      f"• Example: `+help setup`.\n"
                                      f"Other Info:\n"
                                      f"• [Support Server](https://discord.gg/VmK3hQmysq).\n"
                                      f"• Feel free to share the bot with your friends! [Bot Invite]({self.bot.invite})", colour=0x1faaea)
        if guild.system_channel:
            try:
                await guild.system_channel.send(embed=e)
                return
            except (discord.Forbidden, discord.HTTPException):
                pass
        for c in guild.channels:
            if not isinstance(c, discord.TextChannel):
                continue
            if c.permissions_for(c.guild.get_member(self.bot.user.id)).send_messages:
                try:
                    await c.send(embed=e)
                except (discord.Forbidden, discord.HTTPException):
                    pass
                return

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        queries = ["UPDATE clanmessage SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_member_log SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_last_online_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_cg_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_donation_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_trophies_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_war_feed SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE guilds_prefix SET guild_prefix = NULL WHERE guild_id = $1",
                   ]
        for x in queries:
            await self.bot.db.execute(x, guild.id)
        try:
            del self.bot.prefixes[guild.id]
        except KeyError:
            pass
        try:
            e = discord.Embed(title='Left Guild', color=0xff3333)
            e.add_field(name='Name', value=guild.name)
            e.add_field(name='ID', value=guild.id)
            e.add_field(name='Owner', value=f'{guild.owner} (ID: {guild.owner and guild.owner.id})')
            bots = sum(m.bot for m in guild.members)
            total = guild.member_count
            online = sum(m.status is discord.Status.online for m in guild.members)
            e.add_field(name='Members', value=str(total))
            e.add_field(name='Bots', value=f'{bots} ({bots / total:.2%})')
            e.add_field(name='Online', value=f'{online} ({online / total:.2%})')

            if guild.icon:
                e.set_thumbnail(url=guild.icon_url)
            await self.bot.get_channel(786606908613984296).send(embed=e)
        except AttributeError:
            pass

    @commands.Cog.listener()
    async def on_command(self, ctx):
        if ctx.command is None:
            return
        if ctx.author.id in [554882868091027456, 753235286066200596]:
            return
        command = ctx.command.qualified_name
        self.bot.command_stats[command] += 1
        message = ctx.message
        if ctx.guild is None:
            destination = 'Private Message'
        else:
            destination = f'#{message.channel} ({message.guild})'
        print(f'{datetime.now(pytz.timezone("Asia/Kolkata"))}: {message.author}({message.author.id}) in {destination}: {message.content}')

    @commands.is_owner()
    @commands.command(name='commandstats')
    async def command_stats(self, ctx, limit=20):
        counter = self.bot.command_stats
        width = len(max(counter, key=len))

        if limit > 0:
            common = counter.most_common(limit)
        else:
            common = counter.most_common()[limit:]

        output = '\n'.join(f'{k:<{width}}: {c}' for k, c in common)
        await ctx.send(f'```\n{output}\n```')

    @coc.ClientEvents.maintenance_start()
    async def on_maintenance(self):
        self.bot.maintenance = True
        await self.bot.get_channel(777866542489927732).send("Maintenance break started. Commands will not work for a while!")

    @coc.ClientEvents.maintenance_completion()
    async def on_maintenance_completion(self, time_started):
        self.bot.maintenance = False
        await self.bot.get_channel(777866542489927732).send(f"Maintenance Ended, Started - {human_timedelta(time_started, brief=False, suffix=True)}")


def setup(bot):
    if not hasattr(bot, 'command_stats'):
        bot.command_stats = Counter()
    bot.add_cog(BotEvents(bot))