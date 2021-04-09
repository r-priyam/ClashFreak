import psutil
import discord
from discord.ext import commands
from cogs.utils import time_danny
from datetime import datetime


class misc(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.invite = self.invite_link
        self.process = psutil.Process()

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
        e = discord.Embed(description=f'You can add bot to Unlimited servers you want and **Each '
                                      f'and Everything of this Bot is Free and Unlimited**. Feel free to share :slight_smile:\n\n'
                                      f'**[Invite Bot](<{self.invite_link}>)**', colour=0x1faaea)
        e.set_author(name='Clash Freak Invite Link', icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    def get_bot_uptime(self, *, brief=False):
        return time_danny.human_timedelta(self.bot.start_time, accuracy=None, brief=brief, suffix=False)

    @commands.command(name="stats")
    async def stats(self, ctx):
        server_count = len(self.bot.guilds)
        embed = discord.Embed(
            title=f"{self.bot.user.name} Stats",
            colour=ctx.author.colour
        )
        support_guild = self.bot.get_guild(788481959835729920)
        owner = await self.bot.get_or_fetch_member(support_guild, 753235286066200596)
        embed.set_author(name=str(owner), icon_url=owner.avatar_url)
        embed.add_field(name="Bot Version", value=self.bot.version)
        embed.add_field(name="Total Servers", value=f"{server_count}")

        memory_usage = self.process.memory_full_info().uss / 1024 ** 2
        embed.add_field(name='RAM Usage', value=f'{memory_usage:.2f} MB')
        embed.add_field(name="Uptime", value=f"{self.get_bot_uptime()}")
        embed.set_footer(text=f'Made with discord.py and coc.py', icon_url='http://i.imgur.com/5BFecvA.png')
        embed.set_thumbnail(url=self.bot.user.avatar_url)
        await ctx.send(embed=embed)

    @commands.command(hidden=True)
    @commands.is_owner()
    async def echo(self, ctx, *, message=None):
        message = message or "Please provide the message to be repeated."
        await ctx.message.delete()
        await ctx.send(message)

    async def say_permissions(self, ctx, member, channel):
        bot_perms = ["Manage Server", "Read Messages", "External Emojis", "Send Messages", "Manage Channels",
                     "Manage Messages", "Embed Links", "Read Message History", "Add Reactions", "Attach Files"]
        permissions = channel.permissions_for(member)
        e = discord.Embed(colour=0x1faaea, timestamp=datetime.utcnow())
        e.set_author(name='Clash Freak Permissions', icon_url=self.bot.user.avatar_url)
        allowed, denied = [], []
        for name, value in permissions:
            name = name.replace('_', ' ').replace('guild', 'server').title()
            if value:
                allowed.append(name)
            else:
                denied.append(name)
        allowed_perms = ''
        not_allowed = ''
        for x in allowed:
            for y in bot_perms:
                if x == y:
                    allowed_perms += f"<a:a_tick:811552266943332372> **`{y}`**\n"

        for x in denied:
            for y in bot_perms:
                if x == y:
                    not_allowed += f"<a:a_cross:811552265823060009>**`{y}`**\n"

        if len(not_allowed) == 0:
            e.add_field(name='Allowed Permissions', value=f'{allowed_perms}', inline=False)
        else:
            e.add_field(name='Allowed Permissions', value=f'{allowed_perms}', inline=False)
            e.add_field(name='Not Allowed Permissions', value=f'{not_allowed}', inline=False)
        await ctx.send(embed=e)

    @commands.command()
    async def permissions(self, ctx, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        member = ctx.guild.me
        await self.say_permissions(ctx, member, channel)

    @permissions.error
    async def permissions_error(self, ctx, error):
        if isinstance(error, commands.ChannelNotFound):
            await ctx.send("**Channel Not Found!**")
    # @commands.command()
    # async def ping(self, ctx):
    #     fmt = "\n".join(f'Latency: {n * 1000:.2f}ms' for i, n in self.bot.latencies)
    #     e = discord.Embed(title=":ping_pong: Pong!", description=fmt, colour=0x1faaea)
    #     await ctx.send(embed=e)


def setup(bot):
    bot.add_cog(misc(bot))
