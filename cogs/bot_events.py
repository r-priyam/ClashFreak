from datetime import datetime

import coc
import discord
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands, tasks

import secrets
from cogs.utils.emojis import labels
from cogs.utils.time_danny import human_timedelta


class BotEvents(commands.Cog, command_attrs=dict(hidden=True)):
    def __init__(self, bot):
        self.bot = bot
        bot.maintenance = False
        bot.clan_embed_sync = datetime.utcnow()
        bot.clan_donation_board = datetime.utcnow()
        bot.war_feed_sync = datetime.utcnow()
        bot.last_online_sync = datetime.utcnow()
        self._message = ' Road to 350 Servers ☘, Feel free to share!'
        self.stats.start()
        self.bot.scheduler.add_job(self.set, CronTrigger(minute='10'))
        listeners = (self.on_maintenance,
                     self.on_maintenance_completion,
                     self.on_season_start)
        self.bot.coc_events.add_events(*listeners)

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_maintenance,
                                          self.on_maintenance_completion)
        self.bot.scheduler.remove_job(self.set)

    @discord.utils.cached_property
    def webhook(self):
        wh_id, wh_token = secrets.stat_webhook
        hook = discord.Webhook.partial(id=wh_id, token=wh_token, adapter=discord.AsyncWebhookAdapter(self.bot.session))
        return hook

    @discord.utils.cached_property
    def maintenance_webhook(self):
        wh_id, wh_token = secrets.maintenance_webhook
        maintenance_webhook = discord.Webhook.partial(id=wh_id, token=wh_token,
                                                      adapter=discord.AsyncWebhookAdapter(self.bot.session))
        return maintenance_webhook

    @tasks.loop(seconds=600)
    async def stats(self):
        await self.bot.wait_until_ready()
        players = await self.bot.db.fetchrow("SELECT COUNT(*) FROM players")
        clans = await self.bot.db.fetchrow("SELECT COUNT(*) FROM clans")
        verified_clans = await self.bot.db.fetchrow("SELECT COUNT(*) FROM clan_ver_conf")
        embeds = await self.bot.db.fetchrow("SELECT COUNT(*) FROM clanmessage WHERE channel_id IS NOT NULL")
        war_feeds = await self.bot.db.fetchrow("SELECT COUNT(*) FROM clan_war_feed WHERE channel_id IS NOT NULL")
        super_troops = await self.bot.db.fetchrow("SELECT COUNT(*) FROM clan_super_troops_board WHERE toggle IS TRUE")
        last_online = await self.bot.db.fetchrow(
            "SELECT COUNT(*) FROM clan_last_online_board WHERE channel_id IS NOT NULL")
        players_track = await self.bot.db.fetchrow("SELECT COUNT(DISTINCT player_tag) FROM clan_activity_tracker")

        embed = discord.Embed(color=0x1faaea, timestamp=datetime.utcnow())
        embed.set_author(name='Clash Freak Stats', icon_url=self.bot.user.avatar_url)
        embed.add_field(name='Total Link Stats',
                        value=f"<:01:813801187727245422> Player Accounts Linked: {players['count']}\n"
                              f"<:02:813801187992141824> Player Clans Linked: {clans['count']}\n"
                              f"<:03:813801187882172466> Verified Clans: {verified_clans['count']}",
                        inline=False)
        embed.add_field(name='Total Automation Stats',
                        value=f"<:01:813839265876148224> Clan Embeds: {embeds['count']}\n"
                              f"<:02:813839266630467604> Member Logs: {len(self.bot.clan_member_logs_tags)}\n"
                              f"<:03:813839266554970142> Games Board: {len(self.bot.clan_games_tags)}\n"
                              f"<:04:813839266861416448> War Feeds: {war_feeds['count']}\n"
                              f"<:05:813839267553476608> Donation Logs: {len(self.bot.clan_donation_tags)}\n"
                              f"<:06:813839267369320478> Super Troops Boards: {super_troops['count']}\n"
                              f"<:07:813839267335241768> Last Online Boards: {last_online['count']}\n"
                              f"<:08:813839267465134081> Donation Boards: {len(self.bot.donation_board_tags)}\n",
                        inline=False)
        embed.add_field(name='Total Tracking Stats',
                        value=f"<:01:813852563740033125> Clans: {len(self.bot.last_online_tags)}\n"
                              f"<:02:813852563563741222> Players: {players_track['count']}")
        embed.set_footer(text='Last Updated')
        channel = self.bot.get_channel(845226076896100392)
        message = await channel.fetch_message(845238086984138772)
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
        await self.bot.change_presence(activity=discord.Activity(name=_name, type=getattr(discord.ActivityType, _type,
                                                                                          discord.ActivityType.playing)))

    @commands.is_owner()
    @commands.command(name="botactivity")
    async def set_activity_message(self, ctx, *, text: str):
        self.message = text
        await self.set()
        await ctx.send(embed=discord.Embed(description='Success!'))

    async def send_guild_stats(self, e, guild):
        e.add_field(name='Name', value=guild.name)
        e.add_field(name='ID', value=guild.id)
        e.add_field(name='Shard ID', value=guild.shard_id or 'N/A')
        e.add_field(name='Owner', value=f'{guild.owner} (ID: {guild.owner_id})')

        bots = sum(m.bot for m in guild.members)
        total = guild.member_count
        e.add_field(name='Members', value=str(total))
        e.add_field(name='Bots', value=f'{bots} ({bots / total:.2%})')

        if guild.icon:
            e.set_thumbnail(url=guild.icon_url)

        if guild.me:
            e.timestamp = guild.me.joined_at

        await self.webhook.send(embed=e)

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        if guild.id in self.bot.blacklisted_guilds:
            if guild.system_channel:
                try:
                    await guild.system_channel.send(
                        "Your server is banned from the bot for because of whatever reason(s)."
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
        e = discord.Embed(colour=0x53dda4, title='New Guild')  # green colour
        await self.send_guild_stats(e, guild)
        channel = self.bot.get_channel(845912737744945162)
        await channel.send(f"<:server_joined:845913989279645696> Joined Server: {guild.name}({guild.id}).\n"
                           f"Now connected to {len(self.bot.guilds)}.")
        e = discord.Embed(
            description=f"Hello there 👋! I am Clash Freak, Thanks for giving me a small place in your Server 😃\n"
                        f"• My prefix is `+` You can change the prefix with `+prefix`\n"
                        f"• Help Command is `+help`\n"
                        f"• Example: `+help setup`.\n"
                        f"Other Info:\n"
                        f"**Bot service is totally Free and Unlimited**\n"
                        f"• [Support Server](https://discord.gg/VmK3hQmysq).\n"
                        f"• **[Support Us On Patreon](https://www.patreon.com/clashfreak)**\n"
                        f"• Feel free to share the bot with your friends! [Bot Invite]({self.bot.invite})",
            colour=0x1faaea)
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
        queries = ["UPDATE clanmessage SET toggle = FALSE WHERE guild_id = $1",
                   "UPDATE clan_member_log SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_last_online_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_cg_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_donation_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_trophies_board SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE clan_war_feed SET channel_id = NULL WHERE guild_id = $1",
                   "UPDATE guilds_prefix SET guild_prefix = NULL WHERE guild_id = $1",
                   "UPDATE clan_donation_logs SET toggle = False WHERE guild_id = $1",
                   "UPDATE clan_super_troops_board SET toggle = False WHERE guild_id = $1"
                   ]
        for x in queries:
            await self.bot.db.execute(x, guild.id)
        try:
            del self.bot.prefixes[guild.id]
        except KeyError:
            pass
        channel = self.bot.get_channel(845912737744945162)
        await channel.send(f"<:server_left:845913220186112000> Left Server: {guild.name}({guild.id}).\n"
                           f"Now connected to {len(self.bot.guilds)}.")
        e = discord.Embed(colour=0xdd5f53, title='Left Guild')  # red colour
        await self.send_guild_stats(e, guild)

    @discord.utils.cached_property
    def verification_webhook(self):
        wh_id, wh_token = secrets.verification_webhook
        hook = discord.Webhook.partial(id=wh_id, token=wh_token, adapter=discord.AsyncWebhookAdapter(self.bot.session))
        return hook

    async def verification_state(self, e, ctx, clan, raw_labels, verification_label):
        clan_labels = ""
        for x in raw_labels:
            clan_labels += f"{labels[x]} {x}\n"

        e.timestamp = datetime.utcnow()
        e.add_field(name="Guild Name", value=ctx.guild.name)
        e.add_field(name="Guild ID", value=ctx.guild.id)
        e.add_field(name="Clan Name", value=clan.name)
        e.add_field(name="Clan Tag", value=clan.tag)
        e.add_field(name="Responsible Author", value=f"{ctx.author} - {ctx.author.id}")
        if not clan_labels:
            e.add_field(name="Clan Labels", value="No Clan Labels")
        else:
            e.add_field(name="Clan Labels", value=clan_labels)
        e.add_field(name="Assigned Verification Label", value=f"{labels[verification_label]} {verification_label}")
        e.set_thumbnail(url=clan.badge.small)
        await self.verification_webhook.send(embed=e)

    @commands.Cog.listener()
    async def on_verification_request(self, ctx, clan, raw_labels, verification_label):
        embed = discord.Embed(title="Verification Request", colour=0xdb7507)
        await self.verification_state(embed, ctx, clan, raw_labels, verification_label)

    @commands.Cog.listener()
    async def on_verification_completion(self, ctx, clan, raw_labels, verification_label):
        embed = discord.Embed(title="Verification Approved", colour=0x53dda4)
        await self.verification_state(embed, ctx, clan, raw_labels, verification_label)

    @commands.Cog.listener()
    async def on_verification_completion_player(self, ctx, clan):
        e = discord.Embed(title="Verification Approved By Player", colour=0x53dda4)
        e.timestamp = datetime.utcnow()
        e.add_field(name="Guild Name", value=ctx.guild.name)
        e.add_field(name="Guild ID", value=ctx.guild.id)
        e.add_field(name="Clan Name", value=clan.name)
        e.add_field(name="Clan Tag", value=clan.tag)
        e.add_field(name="Responsible Author", value=f"{ctx.author} - {ctx.author.id}")
        e.set_thumbnail(url=clan.badge.small)
        await self.verification_webhook.send(embed=e)

    @coc.ClientEvents.maintenance_start()
    async def on_maintenance(self):
        self.bot.maintenance = True
        await self.bot.get_channel(761283707398258728).send(
            "Maintenance break started. Commands will not work for a while!")
        await self.maintenance_webhook.send("Maintenance Break Started!")

    @coc.ClientEvents.maintenance_completion()
    async def on_maintenance_completion(self, time_started):
        self.bot.maintenance = False
        await self.bot.get_channel(761283707398258728).send(
            f"Maintenance Ended, Started - {human_timedelta(time_started)}")
        await self.maintenance_webhook.send(f"Maintenance Break Ended, Started - {human_timedelta(time_started)}")

    @coc.ClientEvents.new_season_start()
    async def on_season_start(self):
        query = """DELETE FROM donation_records WHERE player_tag IS NOT NULL"""
        await self.bot.db.execute(query)

    @commands.Cog.listener()
    async def on_socket_response(self, message):
        if not (stat := message.get('t')):
            try:
                self.bot.socket_stats['undocumented'] += 1
            except KeyError:
                self.bot.socket_stats['undocumented'] = 1
        try:
            self.bot.socket_stats[stat] += 1
        except KeyError:
            self.bot.socket_stats[stat] = 1


def setup(bot):
    bot.add_cog(BotEvents(bot))
