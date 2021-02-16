import coc
import pytz
import discord
from datetime import datetime
from collections import Counter
from discord.ext import commands, tasks
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.time_danny import human_timedelta

IST = pytz.timezone('Asia/Kolkata')


class BotEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.maintenance = False
        self._message = '  +help for commands'
        self.tags_updater.start()
        bot.verified_tags = dict()
        bot.clan_games_tags = list()
        bot.last_online_tags = list()
        bot.clan_member_logs_tags = list()
        self.bot.scheduler.add_job(self.set, CronTrigger(minute='10'))
        self.bot.coc_events.add_events(self.on_maintenance)
        self.bot.coc_events.add_events(self.on_maintenance_completion)

    @tasks.loop(seconds=5)
    async def tags_updater(self):
        await self.bot.wait_until_ready()
        self.bot.coc_events.add_clan_updates(*self.bot.clan_member_logs_tags)
        self.bot.coc_last_online.add_clan_updates(*self.bot.last_online_tags)

    @commands.Cog.listener()
    async def on_ready(self):
        query = "SELECT channel_id FROM disabled_channels"
        fetch = await self.bot.db.fetch(query)
        self.bot.disable = [n[0] for n in fetch]
        print("Fetched all the disabled channel ID's!")

        query = "SELECT guild_id, guild_prefix FROM guilds_prefix WHERE guild_prefix is not null "
        fetch = await self.bot.db.fetch(query)
        self.bot.prefixes = {n["guild_id"]: n["guild_prefix"] for n in fetch}
        print("Fetched all the Custom Prefixes!")

        query = 'SELECT guild_id, clan_tag FROM clan_ver_conf WHERE state IS NOT NULL'
        fetch = await self.bot.db.fetch(query)
        self.bot.verified_tags = {n['clan_tag']: n['guild_id'] for n in fetch}
        print("Fetched all the Verified Clan Tags!")

        query = 'SELECT user_id from blacklisted_users'
        fetch = await self.bot.db.fetch(query)
        self.bot.blacklisted = [n[0] for n in fetch]
        print("Fetched all the Blacklisted Users!")

        query = await self.bot.db.fetch("""SELECT clan_tag FROM clan_last_online_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.bot.last_online_tags = [n[0] for n in query]
        print("Fetched all the tags for Last Online!")

        query = await self.bot.db.fetch("""SELECT clan_tag FROM clan_member_log WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.bot.clan_member_logs_tags = [n[0] for n in query]
        print("Fetched all the tags for Clan Member Log!")

        query_clan_games = await self.bot.db.fetch("""SELECT clan_tag FROM clan_cg_board WHERE clan_tag LIKE '#%' AND channel_id IS NOT NULL""")
        self.bot.clan_games_tags = [n[0] for n in query_clan_games]
        print("Fetched all the tags for Clan Games!")

        query_war_update_tags = await self.bot.db.fetch("""SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL AND update IS True""")
        self.bot.war_tags = [n[0] for n in query_war_update_tags]
        print("Fetched all the Battle day Clan Tags for War Feed Message Update!")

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
        e = discord.Embed(title='Joined Guild', color=0x99ff66)
        e.add_field(name='Name', value=guild.name)
        e.add_field(name='ID', value=guild.id)
        # e.add_field(name='Shard ID', value=guild.shard_id)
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
        del self.bot.prefixes[guild.id]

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
        print(f'{datetime.now(IST)}: {message.author}({message.author.id}) in {destination}: {message.content}')

    @commands.command(hidden=True)
    @commands.is_owner()
    async def commandstats(self, ctx, limit=20):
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