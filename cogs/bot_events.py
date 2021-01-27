import coc
import pytz
import discord
from datetime import datetime
from collections import Counter
from discord.ext import commands
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.time_danny import human_timedelta

IST = pytz.timezone('Asia/Kolkata')


class BotEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._message = '  +help for commands'
        self.bot.scheduler.add_job(self.set, CronTrigger(minute='0, 10, 20, 30, 40, 50'))
        self.bot.coc_events.add_events(self.on_maintenance)
        self.bot.coc_events.add_events(self.on_maintenance_completion)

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
        e.add_field(name='Shard ID', value=guild.shard_id)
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
    async def on_guild_remove(self, guild):
        e = discord.Embed(title='Left Guild', color=0xff3333)
        e.add_field(name='Name', value=guild.name)
        e.add_field(name='ID', value=guild.id)
        e.add_field(name='Shard ID', value=guild.shard_id)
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
        print("Maintenance Started")
        await self.bot.get_channel(777866542489927732).send("Maintenance break started. Commands will not work for a while!")

    @coc.ClientEvents.maintenance_completion()
    async def on_maintenance_completion(self, time_started):
        await self.bot.get_channel(777866542489927732).send(f"Maintenance Ended, Started - {human_timedelta(time_started, brief=False, suffix=True)}")


def setup(bot):
    if not hasattr(bot, 'command_stats'):
        bot.command_stats = Counter()
    bot.add_cog(BotEvents(bot))