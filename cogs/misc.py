import asyncio
from datetime import datetime

import coc
import discord
from discord.ext import commands

from cogs.utils.error_handler import error_handler
from cogs.utils.paginator import EmbedPages
from cogs.utils.time_danny import human_timedelta


class Misc(commands.Cog):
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
        e = discord.Embed(description=f'You can add bot to Unlimited servers you want and **Each '
                                      f'and Everything of this Bot is Free and Unlimited**. Feel free to share :slight_smile:\n\n'
                                      f'**[Invite Bot](<{self.invite_link}>)**', colour=0x1faaea)
        e.set_author(name='Clash Freak Invite Link', icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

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

    @commands.command()
    async def about(self, ctx):
        embed = discord.Embed(title=f"About {self.bot.user.name}",
                              description='A Clash of Clans Free Discord bot to bring the Game things outside of Game '
                                          'too.\nBot is made up with **[discord.py](https://github.com/Rapptz/discord.py)** '
                                          'and **[coc.py](https://github.com/mathsman5133/coc.py)**',
                              colour=ctx.author.colour)
        support_guild = self.bot.get_guild(788481959835729920)
        owner = await self.bot.get_or_fetch_member(support_guild, 753235286066200596)
        embed.set_author(name=str(owner), icon_url=owner.avatar_url)
        embed.add_field(name='Support Bot', value='**[Bot Patreon](https://www.patreon.com/clashfreak)**', inline=False)
        embed.add_field(name='Support Server', value='**[Official Bot Server](https://discord.gg/VmK3hQmysq)**', inline=False)
        embed.add_field(name='Note:', value=f"This content is not affiliated with, endorsed, sponsored, or specifically "
                                            f"approved by Supercell and Supercell is not responsible for it. For more "
                                            f"information see **[Supercell’s Fan Content Policy]"
                                            f"(https://www.supercell.com/fan-content-policy)**", inline=False)
        embed.set_footer(text='© Clash Freak 2021 | All rights reserved.', icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=embed)

    @commands.group(invoke_without_command=True)
    @commands.cooldown(3, 5, commands.BucketType.user)
    async def kick(self, ctx, player_tag):
        player_tag = coc.utils.correct_tag(player_tag)
        if not coc.utils.is_valid_tag(player_tag):
            embed = ctx.error_helper.error_embed(
                description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Player for the provided tag doesn't exist. Please check your tag!")
            return await ctx.send(embed=embed)

        def check(abc):
            return abc.author.id == ctx.author.id and abc.channel == ctx.channel

        await ctx.send(
            "Please provide me the Clan Tag for which you would like to add a Flag/Note on a player. You have "
            "**1 Minute** to do so.")
        try:
            clan_tag = await self.bot.wait_for("message", check=check, timeout=60.0)
        except asyncio.TimeoutError:
            return await ctx.send(
                f"You took too long to answer! Please run the command again if you want to flag {player.name}.")

        clan_tag = coc.utils.correct_tag(clan_tag.content.strip())
        if not coc.utils.is_valid_tag(clan_tag):
            embed = ctx.error_helper.error_embed(
                description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Clan for the provided tag doesn't exist. Please check your tag!")
            return await ctx.send(embed=embed)

        await ctx.send(
            f"Please provide me the reason to add a Flag/Note for {player.name}. **You have 1 Minute to do so!**")

        try:
            reason = await self.bot.wait_for("message", check=check, timeout=60.0)
        except asyncio.TimeoutError:
            return await ctx.send(
                f"You took too long to answer! Please run the command again if you want to flag {player.name}.")

        fetch_check = await ctx.db.fetch(
            "SELECT player_tag FROM player_flags WHERE player_tag = $1 AND clan_tag = $2",
            player.tag, clan.tag)
        if not fetch_check:
            query = """INSERT INTO player_flags (player_tag, clan_tag, reason, responsible_author, timestamp) 
                           VALUES ($1, $2, $3, $4, $5)"""
            await ctx.db.execute(query, player.tag, clan.tag, reason.content, ctx.author.id, datetime.utcnow())
            await ctx.send(
                f"Successfully flagged player {player.name} for {clan.name} with reason {reason.content}")
        else:
            await ctx.db.execute("UPDATE player_flags SET reason = $1 WHERE player_tag = $2 AND clan_tag = $3",
                                 reason.content, player.tag, clan.tag)

    @kick.command()
    async def check(self, ctx, player_tag):
        player_tag = coc.utils.correct_tag(player_tag)
        if not coc.utils.is_valid_tag(player_tag):
            embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Player for the provided tag doesn't exist. Please check your tag!")
            return await ctx.send(embed=embed)

        query = "SELECT responsible_author, clan_tag, reason, timestamp FROM player_flags WHERE player_tag = $1"
        fetch = await ctx.db.fetch(query, player.tag)
        if not fetch:
            embed = ctx.error_helper.error_embed(
                description=f"I can't find any flag note for the provided tag - {player.tag}")
            return await ctx.send(embed=embed)
        else:
            data = {n["clan_tag"]: {'flagged_by': n['responsible_author'], 'reason': n['reason'],
                                    'flagged_time': n['timestamp']} for n in fetch}
            total_embeds = []
            for clan_tag, details in data.items():
                embed = discord.Embed(colour=discord.Colour.red(), timestamp=datetime.utcnow())
                embed.title = f"Flag info for {player.tag}"
                desc = f"Flagged by - <@{details['flagged_by']}>\nClan Tag - {clan_tag}\nReason - {details['reason']}\n" \
                       f"Flagged Time - {human_timedelta(details['flagged_time'])}"
                embed.description = desc
                total_embeds.append(embed)
            p = EmbedPages(ctx, entries=total_embeds, per_page=1)
            await p.paginate()

    # @kick.command()
    # async def remove(self, ctx, player_tag):
    #     player_tag = coc.utils.correct_tag(player_tag)
    #     if not coc.utils.is_valid_tag(player_tag):
    #         embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
    #         return await ctx.send(embed=embed)
    #     try:
    #         player = await ctx.coc.get_player(player_tag)
    #     except coc.NotFound:
    #         embed = ctx.error_helper.error_embed(
    #             description="Player for the provided tag doesn't exist. Please check your tag!")
    #         return await ctx.send(embed=embed)
    #     fetch = await ctx.db.fetch("SELECT player_tag FROM player_flags WHERE player_tag = $1")
    #     if not fetch:
    #         embed = ctx.error_helper.error_embed(description="Can't fine any flagged record for the provided player tag.")
    #         return await ctx.send(embed=embed)
    #     else:

    @check.error
    @kick.error
    async def check_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, commands.MissingRequiredArgument):
            embed = ctx.error_helper.error_embed(description="Please provide me the Clan Tag too")
            await ctx.send(embed=embed)
        else:
            await error_handler(ctx, exception)


def setup(bot):
    bot.add_cog(Misc(bot))
