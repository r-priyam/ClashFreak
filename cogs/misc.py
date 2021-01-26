import platform
import coc
import discord
from discord.ext import commands
from cogs.utils import time_danny
from psutil import Process, virtual_memory


class misc(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.invite = self.invite_link

    @property
    def invite_link(self):
        perms = discord.Permissions.none()
        perms.manage_guild = True
        perms.read_messages = True
        perms.external_emojis = True
        perms.send_messages = True
        perms.manage_channels = True
        perms.manage_messages = True
        perms.embed_links = True
        perms.read_message_history = True
        perms.add_reactions = True
        perms.attach_files = True
        return discord.utils.oauth_url(self.bot.client_id, perms)

    @commands.command(name="invite")
    async def invite(self, ctx):
        e = discord.Embed(title='Clash Freak invite link', description=f'<{self.invite_link}>', colour=0x1faaea)
        await ctx.send(embed=e)

    @commands.command(
        name="stats", description="A useful command that displays bot statistics."
    )
    async def stats(self, ctx):
        python_version = platform.python_version()
        dpy_version = discord.__version__
        coc_version = coc.__version__
        server_count = len(self.bot.guilds)
        proc = Process()
        with proc.oneshot():
            mem_total = virtual_memory().total / (1024 ** 2)
            mem_of_total = proc.memory_percent()
            mem_usage = mem_total * (mem_of_total / 100)

        embed = discord.Embed(
            title=f"{self.bot.user.name} Stats",
            colour=ctx.author.colour
        )

        embed.add_field(name="Bot Version:", value=self.bot.version)
        embed.add_field(name="Python Version:", value=python_version)
        embed.add_field(name="discord.py Version", value=dpy_version)
        embed.add_field(name="coc.py Version", value=coc_version)
        embed.add_field(name="Total Servers:", value=f"{server_count}")
        embed.add_field(name="Memory Usage", value=f"{mem_usage:,.3f}")

        embed.set_footer(text="© 2020 NiCk#8044", icon_url='https://cdn.discordapp.com/avatars/753235286066200596/a30c3f3a18371f44a4b32d9096242148.webp?size=1024')
        embed.set_author(name=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        embed.set_thumbnail(url=self.bot.user.avatar_url)
        await ctx.send(embed=embed)

    @commands.command(
        name="echo",
        description="A simple command that repeats the users input back to them.",
        usage="[Message]",
        hidden=True
    )
    @commands.is_owner()
    async def echo(self, ctx, *, message=None):
        message = message or "Please provide the message to be repeated."
        await ctx.message.delete()
        await ctx.send(message)

    def get_bot_uptime(self, *, brief=False):
        return time_danny.human_timedelta(self.bot.start_time, accuracy=None, brief=brief, suffix=False)

    @commands.command(name='uptime', help='Returns the amount of time the bot has been online.')
    async def uptime(self, ctx):
        await ctx.send(embed=discord.Embed(description=f'**{self.get_bot_uptime()}**', colour=0x1faaea))

    @commands.command()
    async def ping(self, ctx):
        fmt = "\n".join(f'Latency: {n * 1000:.2f}ms' for i, n in self.bot.latencies)
        e = discord.Embed(title=":ping_pong: Pong!", description=fmt, colour=0x1faaea)
        await ctx.send(embed=e)


def setup(bot):
    bot.add_cog(misc(bot))
