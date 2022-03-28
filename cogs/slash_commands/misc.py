from __future__ import annotations

import itertools
import random
from collections import Counter
from typing import Optional

import coc
import discord
from discord import app_commands

from cogs.utils import emojis
from cogs.utils.paginator import Pages, SimplePageSource
from cogs.utils.time_danny import human_timedelta
from core import ClashFreak
from core.cog import Cog


class MiscAppCommands(Cog):
    @property
    def invite_link(self):
        perms = discord.Permissions.none()
        perms.read_messages = True
        perms.external_emojis = True
        perms.send_messages = True
        perms.manage_channels = True
        perms.manage_messages = True
        perms.embed_links = True
        perms.read_message_history = True
        perms.add_reactions = True
        perms.attach_files = True
        return discord.utils.oauth_url(self.bot.client_id, permissions=perms)

    @app_commands.command(description='Get the invite link for the bot.')
    async def invite(self, interaction: discord.Interaction):
        assert self.bot.user

        e = discord.Embed(
            description="As of 26 February 2022, bot is private as I stopped working on this bot. "
            "It will keep running in those servers in which it was added before this. But, do note that if you kick "
            "the bot then you can't add back again. Peace✌️",
            colour=0x1FAAEA,
        ).set_author(name="Clash Freak (Private)", icon_url=self.bot.user.display_avatar.url)
        await interaction.response.send_message(embed=e)

    @app_commands.command(description='Get bot permissions for the channel')
    async def permissions(self, interaction: discord.Interaction):
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.")
            return

        assert self.bot.user

        channel = interaction.channel
        member = interaction.guild.me
        bot_perms = [
            "Manage Server",
            "Read Messages",
            "External Emojis",
            "Send Messages",
            "Manage Channels",
            "Manage Messages",
            "Embed Links",
            "Read Message History",
            "Add Reactions",
            "Attach Files",
        ]
        permissions = channel.permissions_for(member)  # type: ignore
        e = discord.Embed(colour=0x1FAAEA, timestamp=discord.utils.utcnow())
        e.set_author(name="Clash Freak Permissions", icon_url=self.bot.user.display_avatar.url)
        allowed, denied = [], []
        for name, value in permissions:
            name = name.replace("_", " ").replace("guild", "server").title()
            if value:
                allowed.append(name)
            else:
                denied.append(name)
        allowed_perms = ""
        not_allowed = ""
        for x, y in itertools.product(allowed, bot_perms):
            if x == y:
                allowed_perms += f"<a:a_tick:811552266943332372> **`{y}`**\n"

        for x, y in itertools.product(denied, bot_perms):
            if x == y:
                not_allowed += f"<a:a_cross:811552265823060009>**`{y}`**\n"

        e.add_field(name="Allowed Permissions", value=f"{allowed_perms}", inline=False)
        if len(not_allowed) != 0:
            e.add_field(name="Not Allowed Permissions", value=f"{not_allowed}", inline=False)
        await interaction.response.send_message(embed=e)

    @app_commands.command(description='Basic information about the bot')
    async def about(self, interaction: discord.Interaction):
        assert self.bot.user
        support_guild = self.bot.get_guild(788481959835729920)
        owner = await self.bot.get_or_fetch_member(support_guild, 753235286066200596)

        embed = (
            discord.Embed(
                title=f"About {self.bot.user.name}",
                description="A Clash of Clans discord bot to bring the game things outside of game "
                "too.\nBot is made up with **[discord.py]"
                "(https://github.com/Rapptz/discord.py)** and **[coc.py]"
                "(https://github.com/mathsman5133/coc.py)**",
                colour=interaction.user.colour,
            )
            .set_author(name=str(owner), icon_url=owner.display_avatar.url)  # type: ignore - I know it will cache me
            .add_field(name="Support Bot", value="**[Bot Patreon](https://www.patreon.com/clashfreak)**", inline=False)
            .add_field(
                name="Support Server", value="**[Official Bot Server](https://discord.gg/VmK3hQmysq)**", inline=False
            )
            .add_field(
                name="Note:",
                value="This content is not affiliated with, endorsed, sponsored, or specifically approved by "
                "Supercell and Supercell is not responsible for it. For more information see **[Supercell’s Fan "
                "Content Policy](https://www.supercell.com/fan-content-policy)**",
                inline=False,
            )
            .set_footer(
                text="© Clash Freak 2021 - 2022 | All rights reserved.", icon_url=self.bot.user.display_avatar.url
            )
        )

        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name='serverinfo', description='Get basic information about the server with linked clans info'
    )
    async def server_info(self, interaction: discord.Interaction):
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.")
            return

        if not interaction.guild.chunked:
            await interaction.guild.chunk(cache=True)

        query = """SELECT clan_ver_conf.guild_id, clan_ver_conf.clan_tag, clan_embed.channel_id AS clan_embed,
        clan_member_log.channel_id AS member_log, clan_cg_board.channel_id AS clan_games, clan_war_feed.channel_id AS
        war_feed, clan_last_online_board.channel_id AS last_online, clan_donation_board.channel_id AS donation_board,
        clan_donation_logs.channel_id AS donation_logs, clan_super_troops_board.channel_id AS super_troops FROM
        clan_ver_conf LEFT JOIN clan_embed USING (clan_tag) LEFT JOIN clan_member_log USING (clan_tag) LEFT JOIN
        clan_cg_board USING (clan_tag) LEFT JOIN clan_war_feed USING (clan_tag) LEFT JOIN clan_last_online_board
        USING (clan_tag) LEFT JOIN clan_donation_board USING (clan_tag) LEFT JOIN clan_super_troops_board USING
        (clan_tag) LEFT JOIN clan_donation_logs USING (clan_tag) WHERE clan_ver_conf.guild_id = $1"""
        fetch = await self.db.fetch(query, interaction.guild_id)

        data = {
            n["clan_tag"]: {
                "clan_embed": n["clan_embed"],
                "member_logs": n["member_log"],
                "donation_logs": n["donation_logs"],
                "clan_war_feed": n["war_feed"],
                "donations_board": n["donation_board"],
                "last_online_board": n["last_online"],
                "clan_games_board": n["clan_games"],
                "super_troops_board": n["super_troops"],
            }
            for n in fetch
        }

        everyone = interaction.guild.default_role
        everyone_perms = everyone.permissions.value
        secret = Counter()
        totals = Counter()
        for channel in interaction.guild.channels:
            allow, deny = channel.overwrites_for(everyone).pair()
            perms = discord.Permissions((everyone_perms & ~deny.value) | allow.value)
            channel_type = type(channel)
            totals[channel_type] += 1
            if not perms.read_messages:
                secret[channel_type] += 1
            elif isinstance(channel, discord.VoiceChannel) and (not perms.connect or not perms.speak):
                secret[channel_type] += 1

        e = discord.Embed(timestamp=discord.utils.utcnow(), colour=discord.Colour.greyple())
        e.title = f"Info For {interaction.guild.name}"
        e.description = (
            f"**Owner**\n<:crown:783289641133801472>{interaction.guild.owner}\n**Guild id**\n{interaction.guild.id}"
        )
        if interaction.guild.icon:
            e.set_thumbnail(url=interaction.guild.icon.url)
        channel_info = []
        key_to_emoji = {
            discord.TextChannel: "<:text_channel:836689730451669012>",
            discord.VoiceChannel: "<:voice_channel:836694639150628914>",
        }
        for key, total in totals.items():
            try:
                emoji = key_to_emoji[key]
            except KeyError:
                continue

            if secrets := secret[key]:
                channel_info.append(f"{emoji} {total} ({secrets} locked)")
            else:
                channel_info.append(f"{emoji} {total}")
        e.add_field(name="Channels Stats", value="\n".join(channel_info), inline=False)
        e.add_field(name="Clash Freak Joined", value=human_timedelta(interaction.guild.me.joined_at), inline=False)
        e.add_field(name="Total Clans Linked", value=str(len(data.values())), inline=False)
        total_embeds = [e]
        if not data:
            embed = discord.Embed(description="No Clan is linked to this server.")
            total_embeds.append(embed)
        else:
            for clan_tag, info in data.items():
                clan = await self.bot.coc_events.get_clan(clan_tag)
                clan_type = ""
                if clan.type == "closed":
                    clan_type = "Closed"
                elif clan.type == "inviteOnly":
                    clan_type = "Invite Only"
                elif clan.type == "open":
                    clan_type = "Open"
                embed = discord.Embed()
                embed.title = clan.name
                embed.url = clan.share_link
                if clan.badge:
                    embed.set_thumbnail(url=clan.badge.url)
                embed.colour = random.choice([0x3399FF, 0x66FFCC, 0x99CCFF, 0x00066CC, 0xFFFF99, 0x0099CC, 0x6666FF])
                embed.timestamp = discord.utils.utcnow()

                data_total = ""
                for automation, channel_id in info.items():
                    if channel_id is None:
                        value = "<:red:770283275246632981>"
                    else:
                        value = f"<#{channel_id}> <:green:770283297422835722>"
                    data_total += f"{automation.replace('_', ' ').title()}: {value}\n"
                embed.description = (
                    f"**Leader**\n<:crown:783289641133801472>"
                    f"{clan.get_member_by(role=coc.Role.leader)}\n**Clan Type**\n"
                    f"{emojis.clan_type_emojis[clan.type]} {clan_type}\n**Clan Location**\n"
                    f"{clan.location}\n**Clan Trophies**\n<:hbt:783285740049006682>{clan.points} "
                    f"<:bbt:783285680750723092>{clan.versus_points}\n\n**Automations**\n{data_total}"
                )
                total_embeds.append(embed)
        pages = Pages(SimplePageSource(total_embeds), interaction=interaction)
        await pages.start()

    @app_commands.command(name='userinfo', description='Get all linked clans and accounts of an user')
    @app_commands.describe(user='The user to get info for')
    async def user_info(self, interaction: discord.Interaction, user: Optional[discord.Member] = None):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        target = user or interaction.user
        query_player = await self.bot.db.fetch("SELECT tag from players where user_id = $1", target.id)
        query_clan = await self.bot.db.fetch("SELECT tag from clans where user_id = $1", target.id)
        player_tag = [n[0] for n in query_player]
        clan_tag = [o[0] for o in query_clan]
        total_accounts = ""
        total_clan = ""

        for idx, a in enumerate(player_tag):
            player = await self.bot.coc.get_player(a)
            total_accounts += f"`{idx + 1} {player.name:<16} {player.tag:<12}`\n"

        for idx, b in enumerate(clan_tag):
            clan = await self.bot.coc.get_clan(b)
            total_clan += f"`{idx + 1} {clan.name:<16} {clan.tag:<12}`\n"

        url = target.display_avatar.url if target.avatar else ""
        if not query_clan and not query_player:
            e = discord.Embed(description="No Clan or Base linked...try adding one first?", colour=0x007ACC)
        elif not query_player:
            e = discord.Embed(colour=0x007ACC)
            e.add_field(name="Clans Linked", value=total_clan, inline=False)
            e.set_author(name=target.name, icon_url=url)
            e.set_footer(text="No Account linked..try adding some?")
        elif not query_clan:
            e = discord.Embed(colour=0x007ACC)
            e.add_field(name="Accounts Linked", value=total_accounts, inline=False)
            e.set_author(name=target.name, icon_url=url)
            e.set_footer(text="No Clan linked..try adding some?")
        else:
            e = discord.Embed(colour=0x007ACC)
            e.add_field(name="Accounts Linked", value=total_accounts, inline=False)
            e.add_field(name="Clans Linked", value=total_clan, inline=False)
            e.set_author(name=target.name, icon_url=url)

        await interaction.edit_original_message(embed=e)


async def setup(bot: ClashFreak):
    await bot.add_cog(MiscAppCommands(bot))
