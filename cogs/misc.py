from __future__ import annotations

import asyncio
import datetime
import random
from collections import Counter
from typing import List, Optional

import coc
import discord
from discord.ext import commands

from cogs.utils import emojis
from cogs.utils.paginator import EmbedPages
from cogs.utils.time_danny import human_timedelta

help_message = """**[Setup](https://www.clashfreak.games/commands#setup)** : `+help Setup`\n
**[Clan/Player Activity](https://www.clashfreak.games/commands#activity)** : `+help Activity`\n
**[Profile](https://www.clashfreak.games/commands#profile)** : `+help Profile`\n
**[Player](https://www.clashfreak.games/commands#player)** : `+help Player`\n
**[Clan](https://www.clashfreak.games/commands#clan)** : `+help Clan`\n
**[War](https://www.clashfreak.games/commands#war)** : `+help War`\n
**[Clan War League](https://www.clashfreak.games/commands#cwl)** : `+help Cwl`\n
**[Tournament](https://www.clashfreak.games/commands#tournament)** : `+help Tournament`\n
**[Config](https://www.clashfreak.games/commands#config)** : `+help Config`\n
**[Misc](https://www.clashfreak.games/commands#misc)** : `+help Misc`\n
**[Support Server](https://discord.gg/VmK3hQmysq)** | **[Support Bot Development](https://www.patreon.com/clashfreak)**
"""


class CommandSelectMenu(discord.ui.Select):
    def __init__(self, bot: commands.Bot, commands: List[commands.Command], prefix, emoji):
        super().__init__(
            placeholder="Select a command...",
            min_values=1,
            max_values=1,
            row=1,
        )
        self.command = commands
        self.bot = bot
        self.prefix = prefix
        self.emoji = emoji
        self.__fill_options()

    def __fill_options(self) -> None:
        for command in self.command:
            self.add_option(label=command.qualified_name, value=command.qualified_name, emoji=self.emoji)

    async def callback(self, interaction: discord.Interaction):
        assert self.view is not None
        value = self.values[0]
        embed = discord.Embed(colour=0x2874A6)
        command = self.bot.get_command(value)
        if command and command.full_parent_name:
            embed.title = self.prefix + command.full_parent_name + " " + command.name
        else:
            embed.title = self.prefix + command.name  # type: ignore

        try:
            if command and command.description and command.help:
                embed.description = f"{command.description}\n\n" f"{command.help.format(prefix=self.prefix)}"
            else:
                embed.description = command.help.format(prefix=self.prefix) or "No help"  # type: ignore
        except AttributeError:
            return
        await interaction.response.edit_message(embeds=[embed])


class HelpSelectMenu(discord.ui.Select["DropdownView"]):
    def __init__(self, bot: commands.Bot, cog: List[commands.Cog], prefix):
        super().__init__(
            placeholder="Select a category...",
            min_values=1,
            max_values=1,
            row=0,
        )
        self.cog = cog
        self.bot = bot
        self.prefix = prefix
        self.cog_emoji = {}
        self.__fill_options()
        self.command_view: Optional[discord.ui.Select] = None

    def __fill_options(self) -> None:
        self.add_option(
            label="Index",
            emoji="\N{WAVING HAND SIGN}",
            value="__index",
            description="The bot help menu.",
        )
        for cog in self.cog:
            description = cog.description.split("\n", 1)[0] or None
            emoji = getattr(cog, "display_emoji", None)
            self.cog_emoji[cog.qualified_name] = emoji
            if not emoji:
                continue
            self.add_option(label=cog.qualified_name, value=cog.qualified_name, description=description, emoji=emoji)

    async def callback(self, interaction: discord.Interaction):
        assert self.view is not None
        value = self.values[0]
        if self.command_view:
            self.view.remove_item(self.command_view)
        if value == "__index":
            e = discord.Embed(description=help_message, colour=0x2874A6)
            e.set_author(
                name="Clash Freak Help Commands",
                url="https://www.clashfreak.games",
                icon_url=self.bot.user.avatar.url,  # type: ignore
            )
            e.set_thumbnail(url=self.bot.user.avatar.url)  # type: ignore
            e.set_footer(text=f'Use "{self.prefix}help Category" for more info on a category')
            await interaction.response.edit_message(embeds=[e], view=self.view)
        elif value == "Setup":
            help_cogs = [self.bot.get_cog("Start"), self.bot.get_cog("Stop")]
            embeds = [GroupHelpPageSource(_cog, prefix=self.prefix).format_page for _cog in help_cogs]
            command = []
            for cog in help_cogs:
                command.extend([command for command in cog.walk_commands()])  # type: ignore
            self.command_view = CommandSelectMenu(self.bot, command, self.prefix, self.cog_emoji[value])
            self.view.add_item(self.command_view)
            await interaction.response.edit_message(embeds=embeds, view=self.view)
        elif value == "Profile":
            help_cogs = [self.bot.get_cog(cog) for cog in ("Profile", "Remove", "ForceAdd", "ForceRemove")]
            embeds = [GroupHelpPageSource(self.bot.get_cog(value), prefix=self.prefix).format_page]
            command = []
            for cog in help_cogs:
                command.extend([command for command in cog.walk_commands()])  # type: ignore
            self.command_view = CommandSelectMenu(self.bot, command, self.prefix, self.cog_emoji[value])
            self.view.add_item(self.command_view)
            await interaction.response.edit_message(embeds=embeds, view=self.view)
        elif value == "Clan":
            help_cogs = [self.bot.get_cog(cog) for cog in ("Clan", "Summary")]
            embeds = [GroupHelpPageSource(_cog, prefix=self.prefix).format_page for _cog in help_cogs]
            command = []
            for cog in help_cogs:
                command.extend([command for command in cog.walk_commands()])  # type: ignore
            self.command_view = CommandSelectMenu(self.bot, command, self.prefix, self.cog_emoji[value])
            self.view.add_item(self.command_view)
            await interaction.response.edit_message(embeds=embeds, view=self.view)
        else:
            command = [command for command in self.bot.get_cog(value).walk_commands()]  # type: ignore
            self.command_view = CommandSelectMenu(self.bot, command, self.prefix, self.cog_emoji[value])  # type: ignore
            self.view.add_item(self.command_view)
            embed = [GroupHelpPageSource(self.bot.get_cog(value), prefix=self.prefix).format_page]
            await interaction.response.edit_message(embeds=embed, view=self.view)


class DropdownView(discord.ui.View):
    def __init__(self, ctx, cogs, prefix):
        super().__init__(timeout=300)
        self.user: Optional[discord.User] = ctx.author
        self.message: Optional[discord.Message] = None
        self.add_item(HelpSelectMenu(bot=ctx.bot, cog=cogs, prefix=prefix))

    async def on_timeout(self) -> None:
        if self.message:
            await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user == interaction.user:
            return True
        await interaction.response.send_message("This help menu can't be controlled by you, sorry!", ephemeral=True)
        return False

    @classmethod
    async def start(cls, ctx, main_embed, cogs, prefix):
        self = cls(ctx, cogs, prefix)
        self.message = await ctx.send(embed=main_embed, view=self)
        return self


class GroupHelpPageSource:
    def __init__(self, group, *, prefix):
        self.group = group
        self.prefix = prefix
        self.title = f"{self.group.qualified_name} Commands"
        self.description = self.group.description

    @property
    def format_page(self):
        embed = discord.Embed(
            title=self.title, description=self.description.format(prefix=self.prefix), colour=0x2874A6
        )
        embed.set_footer(text=f'Use "{self.prefix}help command" for more info on a command.')
        return embed


class MyHelp(commands.HelpCommand):
    def __init__(self):
        super().__init__(
            command_attrs={
                "cooldown": commands.CooldownMapping.from_cooldown(1, 3.0, commands.BucketType.member),
                "help": "Shows help about the bot, a command, or a category",
            }
        )

    @property
    def cogs_list(self) -> List:
        return ["Setup", "Activity", "Profile", "Player", "Clan", "War", "Cwl", "Tournament", "Config", "Misc"]

    async def send(self, **kwargs):
        await self.get_destination().send(**kwargs)

    async def send_bot_help(self, mapping):
        final_cogs = [self.context.bot.get_cog(cog) for cog in self.cogs_list]  # type: ignore
        e = discord.Embed(description=help_message, colour=0x2874A6)
        e.set_author(
            name="Clash Freak Help Commands",
            url="https://www.clashfreak.games",
            icon_url=self.context.bot.user.avatar.url,  # type: ignore
        )
        e.set_thumbnail(url=self.context.bot.user.avatar.url)  # type: ignore
        e.set_footer(text=f'Use "{self.context.clean_prefix}help Category" for more info on a category')  # type: ignore
        await DropdownView.start(self.context, e, final_cogs, self.context.clean_prefix)  # type: ignore

    async def send_command_help(self, command):
        embed = discord.Embed(colour=0x2874A6)
        if command.full_parent_name:
            embed.title = self.context.clean_prefix + command.full_parent_name + " " + command.name  # type: ignore
        else:
            embed.title = self.context.clean_prefix + command.name  # type: ignore

        try:
            if command.description:
                embed.description = (
                    f"{command.description}\n\n" f"{command.help.format(prefix=self.context.clean_prefix)}"
                )
            else:
                embed.description = command.help.format(prefix=self.context.clean_prefix) or "No help"  # type: ignore
        except AttributeError:
            return
        await self.send(embed=embed)

    async def send_group_help(self, group):
        subcommands = group.commands
        if len(subcommands) == 0:
            return await self.send_command_help(group)

        entries = await self.filter_commands(subcommands, sort=True)
        if len(entries) == 0:
            return await self.send_command_help(group)

        embed = discord.Embed(colour=0x2874A6)
        embed.title = f"{self.context.clean_prefix}{group.qualified_name} commands"  # type: ignore
        text = f'Use "{self.context.clean_prefix}help command" for more info on a command.'  # type: ignore
        embed.set_footer(text=text)
        if group.help:
            embed.description = group.help
        for command in entries:
            if command.full_parent_name:
                name = self.context.clean_prefix + command.full_parent_name + " " + command.name  # type: ignore
            else:
                name = self.context.clean_prefix + command.name  # type: ignore

            embed.add_field(name=name, value=command.short_doc or "No help given...", inline=False)
        await self.send(embed=embed)

    async def send_cog_help(self, cog):
        if cog.qualified_name not in self.cogs_list:
            raise commands.BadArgument("No help found for the provided category.")
        if cog.qualified_name == "Setup":
            cogs = [self.context.bot.get_cog("Start"), self.context.bot.get_cog("Stop")]  # type: ignore
            for cog in cogs:
                embed = GroupHelpPageSource(cog, prefix=self.context.clean_prefix)  # type: ignore
                await self.context.send(embed=embed.format_page)  # type: ignore
            return

        embed = GroupHelpPageSource(cog, prefix=self.context.clean_prefix)  # type: ignore
        await self.send(embed=embed.format_page)


class Misc(commands.Cog):
    """All miscellaneous commands for bot.

    **`{prefix}about`**
    Information about the bot

    **`{prefix}invite`**
    Gives the bot invite link. Feel free to share around :)

    **`{prefix}kick PlayerTag`**
    Add a note for a player with a reason why kicked!

    **`{prefix}kick check PlayerTag`**
    Checks if there's any past kick note(s) for a player

    **`{prefix}permissions`**
    Lists bot permissions for the channel

    **`{prefix}serverinfo`**
    Gives the basic server information with the basic information of clans linked to server in pagination format

    **`{prefix}userinfo`**
    Gives the list of all accounts and clans linked with an user
    """

    def __init__(self, bot):
        self.bot = bot
        bot.invite = self.invite_link
        self._original_help_command = bot.help_command
        bot.help_command = MyHelp()
        bot.help_command.cog = self

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="\N{WHITE QUESTION MARK ORNAMENT}")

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

    @commands.command()
    async def invite(self, ctx):
        """Gives the bot invite link. Feel free to share around :)

        **Example**
        <:bluearrow:783289640945713192>`{prefix}invite`"""

        e = discord.Embed(
            description=f"You can add bot to Unlimited servers you want and **Each "
            f"and Everything of this Bot is Free and Unlimited**. Feel free to share "
            f":slight_smile:\n\n**[Invite Bot](<{self.invite_link}>)**",
            colour=0x1FAAEA,
        )
        e.set_author(name="Clash Freak Invite Link", icon_url=self.bot.user.avatar.url)
        await ctx.send(embed=e)

    async def say_permissions(self, ctx, member, channel):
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
        permissions = channel.permissions_for(member)
        e = discord.Embed(colour=0x1FAAEA, timestamp=discord.utils.utcnow())
        e.set_author(name="Clash Freak Permissions", icon_url=self.bot.user.avatar.url)
        allowed, denied = [], []
        for name, value in permissions:
            name = name.replace("_", " ").replace("guild", "server").title()
            if value:
                allowed.append(name)
            else:
                denied.append(name)
        allowed_perms = ""
        not_allowed = ""
        for x in allowed:
            for y in bot_perms:
                if x == y:
                    allowed_perms += f"<a:a_tick:811552266943332372> **`{y}`**\n"

        for x in denied:
            for y in bot_perms:
                if x == y:
                    not_allowed += f"<a:a_cross:811552265823060009>**`{y}`**\n"

        e.add_field(name="Allowed Permissions", value=f"{allowed_perms}", inline=False)
        if len(not_allowed) != 0:
            e.add_field(name="Not Allowed Permissions", value=f"{not_allowed}", inline=False)
        await ctx.send(embed=e)

    @commands.command()
    async def permissions(self, ctx, channel: discord.TextChannel = None):
        """Lists bot permissions for the channel

        **Argument**
        <:don:822863655267074068>`Channel` - **Optional**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}permissions`
        """

        channel = channel or ctx.channel
        member = ctx.guild.me
        await self.say_permissions(ctx, member, channel)

    @commands.command()
    async def about(self, ctx):
        """Information about the bot.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}about`
        """

        embed = discord.Embed(
            title=f"About {self.bot.user.name}",
            description="A Clash of Clans Free Discord bot to bring the Game things outside of Game "
            "too.\nBot is made up with **[discord.py]"
            "(https://github.com/Rapptz/discord.py)** and **[coc.py]"
            "(https://github.com/mathsman5133/coc.py)**",
            colour=ctx.author.colour,
        )
        support_guild = self.bot.get_guild(788481959835729920)
        owner = await self.bot.get_or_fetch_member(support_guild, 753235286066200596)
        embed.set_author(name=str(owner), icon_url=owner.avatar.url)
        embed.add_field(name="Support Bot", value="**[Bot Patreon](https://www.patreon.com/clashfreak)**", inline=False)
        embed.add_field(
            name="Support Server", value="**[Official Bot Server](https://discord.gg/VmK3hQmysq)**", inline=False
        )
        embed.add_field(
            name="Note:",
            value="This content is not affiliated with, endorsed, sponsored, or specifically "
            "approved by Supercell and Supercell is not responsible for it. For more "
            "information see **[Supercell’s Fan Content Policy]"
            "(https://www.supercell.com/fan-content-policy)**",
            inline=False,
        )
        embed.set_footer(text="© Clash Freak 2021 | All rights reserved.", icon_url=self.bot.user.avatar.url)
        await ctx.send(embed=embed)

    @commands.command(aliases=["si"])
    async def serverinfo(self, ctx):
        """Gives the basic server information with the basic information of clans linked to server in pagination format.

        **Example**
        <:bluearrow:783289640945713192>`{prefix}serverinfo`
        """

        if not ctx.guild.chunked:
            async with ctx.typing():
                await ctx.guild.chunk(cache=True)

        query = """SELECT clan_ver_conf.guild_id, clan_ver_conf.clan_tag, clan_embed.channel_id AS clan_embed,
        clan_member_log.channel_id AS member_log, clan_cg_board.channel_id AS clan_games, clan_war_feed.channel_id AS
        war_feed, clan_last_online_board.channel_id AS last_online, clan_donation_board.channel_id AS donation_board,
        clan_donation_logs.channel_id AS donation_logs, clan_super_troops_board.channel_id AS super_troops FROM
        clan_ver_conf LEFT JOIN clan_embed on clan_ver_conf.clan_tag = clan_embed.clan_tag LEFT JOIN clan_member_log
        on clan_ver_conf.clan_tag = clan_member_log.clan_tag LEFT JOIN clan_cg_board on clan_ver_conf.clan_tag =
        clan_cg_board.clan_tag LEFT JOIN clan_war_feed on clan_ver_conf.clan_tag = clan_war_feed.clan_tag LEFT JOIN
        clan_last_online_board on clan_ver_conf.clan_tag = clan_last_online_board.clan_tag LEFT JOIN clan_donation_board
        on clan_ver_conf.clan_tag = clan_donation_board.clan_tag LEFT JOIN clan_super_troops_board on
        clan_ver_conf.clan_tag = clan_super_troops_board.clan_tag LEFT JOIN clan_donation_logs on
        clan_ver_conf.clan_tag = clan_donation_logs.clan_tag WHERE clan_ver_conf.guild_id = $1"""
        fetch = await ctx.bot.db.fetch(query, ctx.guild.id)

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

        total_embeds = []
        everyone = ctx.guild.default_role
        everyone_perms = everyone.permissions.value
        secret = Counter()
        totals = Counter()
        for channel in ctx.guild.channels:
            allow, deny = channel.overwrites_for(everyone).pair()
            perms = discord.Permissions((everyone_perms & ~deny.value) | allow.value)
            channel_type = type(channel)
            totals[channel_type] += 1
            if not perms.read_messages:
                secret[channel_type] += 1
            elif isinstance(channel, discord.VoiceChannel) and (not perms.connect or not perms.speak):
                secret[channel_type] += 1

        e = discord.Embed(timestamp=discord.utils.utcnow(), colour=discord.Colour.greyple())
        e.title = f"Info For {ctx.guild.name}"
        e.description = f"**Owner**\n<:crown:783289641133801472>{ctx.guild.owner}\n**Guild id**\n{ctx.guild.id}"
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon.url)
        channel_info = []
        key_to_emoji = {
            discord.TextChannel: "<:text_channel:836689730451669012>",
            discord.VoiceChannel: "<:voice_channel:836694639150628914>",
        }
        for key, total in totals.items():
            secrets = secret[key]
            try:
                emoji = key_to_emoji[key]
            except KeyError:
                continue

            if secrets:
                channel_info.append(f"{emoji} {total} ({secrets} locked)")
            else:
                channel_info.append(f"{emoji} {total}")
        e.add_field(name="Channels Stats", value="\n".join(channel_info), inline=False)
        e.add_field(name="Clash Freak Joined", value=human_timedelta(ctx.me.joined_at), inline=False)
        e.add_field(name="Total Clans Linked", value=str(len(data.values())), inline=False)
        total_embeds.append(e)

        if not data:
            embed = ctx.error_helper.error_embed(
                description=f"No Clan is linked to this server. Run " f"`{ctx.prefix}help setup` for more help!"
            )
            total_embeds.append(embed)
        else:
            for clan_tag, info in data.items():
                clan = await self.bot.coc_events.get_clan(clan_tag)
                clan_type = ""
                if clan.type == "inviteOnly":
                    clan_type = "Invite Only"
                elif clan.type == "open":
                    clan_type = "Open"
                elif clan.type == "closed":
                    clan_type = "Closed"
                embed = discord.Embed()
                embed.title = clan.name
                embed.url = clan.share_link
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
        p = EmbedPages(ctx, entries=total_embeds, per_page=1)
        await p.paginate()

    @commands.group(invoke_without_command=True)
    @commands.cooldown(3, 5, commands.BucketType.user)
    async def kick(self, ctx, player_tag):
        """This command will have some tweaks in upcoming update so no help for now"""
        player_tag = coc.utils.correct_tag(player_tag)
        if not coc.utils.is_valid_tag(player_tag):
            embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Player for the provided tag doesn't exist. Please check your tag!"
            )
            return await ctx.send(embed=embed)

        def check(abc):
            return abc.author.id == ctx.author.id and abc.channel == ctx.channel

        await ctx.send(
            "Please provide me the Clan Tag for which you would like to add a Flag/Note on a player. You have "
            "**1 Minute** to do so."
        )
        try:
            clan_tag = await self.bot.wait_for("message", check=check, timeout=60.0)
        except asyncio.TimeoutError:
            return await ctx.send(
                f"You took too long to answer! Please run the command again if you want to flag {player.name}."
            )

        clan_tag = coc.utils.correct_tag(clan_tag.content.strip())
        if not coc.utils.is_valid_tag(clan_tag):
            embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Clan for the provided tag doesn't exist. Please check your tag!"
            )
            return await ctx.send(embed=embed)

        await ctx.send(
            f"Please provide me the reason to add a Flag/Note for {player.name}. **You have 1 Minute to do so!**"
        )

        try:
            reason = await self.bot.wait_for("message", check=check, timeout=60.0)
        except asyncio.TimeoutError:
            return await ctx.send(
                f"You took too long to answer! Please run the command again if you want to flag {player.name}."
            )

        fetch_check = await ctx.db.fetch(
            "SELECT player_tag FROM player_flags WHERE player_tag = $1 AND clan_tag = $2", player.tag, clan.tag
        )
        if not fetch_check:
            query = """INSERT INTO player_flags (player_tag, clan_tag, reason, responsible_author, timestamp)
                           VALUES ($1, $2, $3, $4, $5)"""
            await ctx.db.execute(query, player.tag, clan.tag, reason.content, ctx.author.id, datetime.datetime.utcnow())
            await ctx.send(f"Successfully flagged player {player.name} for {clan.name} with reason {reason.content}")
        else:
            await ctx.db.execute(
                "UPDATE player_flags SET reason = $1 WHERE player_tag = $2 AND clan_tag = $3",
                reason.content,
                player.tag,
                clan.tag,
            )

    @kick.command()
    async def check(self, ctx, player_tag):
        """This command will have some tweaks in upcoming update so no help for now"""
        player_tag = coc.utils.correct_tag(player_tag)
        if not coc.utils.is_valid_tag(player_tag):
            embed = ctx.error_helper.error_embed(description="You didn't give me a proper tag, Please check your tag!")
            return await ctx.send(embed=embed)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            embed = ctx.error_helper.error_embed(
                description="Player for the provided tag doesn't exist. Please check your tag!"
            )
            return await ctx.send(embed=embed)

        query = "SELECT responsible_author, clan_tag, reason, timestamp FROM player_flags WHERE player_tag = $1"
        fetch = await ctx.db.fetch(query, player.tag)
        if not fetch:
            embed = ctx.error_helper.error_embed(
                description=f"I can't find any flag note for the provided tag - {player.tag}"
            )
            return await ctx.send(embed=embed)
        else:
            data = {
                n["clan_tag"]: {
                    "flagged_by": n["responsible_author"],
                    "reason": n["reason"],
                    "flagged_time": n["timestamp"],
                }
                for n in fetch
            }
            total_embeds = []
            for clan_tag, details in data.items():
                embed = discord.Embed(colour=discord.Colour.red(), timestamp=discord.utils.utcnow())
                embed.title = f"Flag info for {player.tag}"
                desc = (
                    f"Flagged by - <@{details['flagged_by']}>\nClan Tag - {clan_tag}\nReason - "
                    f"{details['reason']}\nFlagged Time - {human_timedelta(details['flagged_time'])}"
                )
                embed.description = desc
                total_embeds.append(embed)
            p = EmbedPages(ctx, entries=total_embeds, per_page=1)
            await p.paginate()

    @commands.command(aliases=["ui"])
    async def userinfo(self, ctx, target: discord.Member = None):
        """Gives the list of all accounts and clans linked with an user.

        **Argument**
        <:don:822863655267074068>`User` - **Optional**

        **Example**
        <:bluearrow:783289640945713192>`{prefix}userinfo`
        """

        target = target or ctx.author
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

        url = ""
        if target.avatar:
            url = target.avatar.url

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

        await ctx.send(embed=e)


def setup(bot):
    bot.add_cog(Misc(bot))
