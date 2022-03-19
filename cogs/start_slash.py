from __future__ import annotations

import asyncio
from typing import Optional

import asyncpg
import coc
import discord
from discord import app_commands
from discord.app_commands import Choice
from discord.ext import commands

from bot import ClashFreak
from cogs.utils.colours import clan_embed_colour
from cogs.utils.helper_classes import Verification
from cogs.utils.tasks_helper import donation_board, embed_update, super_troops_board
from cogs.utils.time_danny import human_timedelta


class StartCommands(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot: ClashFreak = bot
        self.clan_tag: Optional[str] = None
        self.coc: coc.client.Client = bot.coc
        self.db: asyncpg.Connection = bot.db
        self.clan: Optional[coc.Clan] = None
        self.interaction: Optional[discord.Interaction] = None

    async def last_online_message(self, clan: coc.Clan) -> discord.Embed:
        to_insert = []
        query = """INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)
                   SELECT x.clan_name, x.clan_tag, x.player_name, x.player_tag FROM jsonb_to_recordset($1::jsonb)
                   AS x (clan_name TEXT, clan_tag TEXT, player_name TEXT, player_tag TEXT)
                   ON CONFLICT (player_tag) DO UPDATE SET clan_name = excluded.clan_name, clan_tag = excluded.clan_tag,
                   player_name = excluded.player_name
                """

        async for player in self.clan.get_detailed_members():  # type: ignore
            to_insert.append(
                {
                    "clan_name": player.clan.name,
                    "clan_tag": player.clan.tag,
                    "player_name": player.name,
                    "player_tag": player.tag,
                }
            )
            await asyncio.sleep(0.01)
        await self.bot.db.execute(query, to_insert)

        colour = await clan_embed_colour(clan.level)
        query = """SELECT player_name, last_updated FROM last_online_data WHERE clan_tag = $1 ORDER BY last_updated
                   DESC NULLS LAST
                """
        fetch_data = await self.bot.db.fetch(query, clan.tag)

        last_online_data = ""
        last_online = [(n["last_updated"], n["player_name"]) for n in fetch_data]
        for details in last_online:
            converted_time = (
                f"{human_timedelta(details[0], accuracy=2, brief=True, suffix=False)}"
                if details[0] is not None
                else str(None)
            )
            last_online_data += f"{converted_time:<13}{details[1]}\n"
        embed = discord.Embed(
            description=f"```Last Online  In Game Name\n{last_online_data}```",
            colour=colour,
            timestamp=discord.utils.utcnow(),
        )
        embed.set_footer(text="Last updated", icon_url=self.bot.user.display_avatar.url)  # type: ignore
        embed.set_author(name=clan.name, icon_url=clan.badge.url)  # type: ignore
        return embed

    async def already_running_error(self, detail: str, check: int = 0) -> None:
        assert self.interaction and self.clan

        e = discord.Embed(title='Error', color=0xFF3333)
        if self.clan.badge:
            e.set_author(name=self.clan.name, icon_url=self.clan.badge.small)
        if check == 1:
            e.description = (
                (
                    f"{detail} is already running in {self.interaction.channel.mention} for the clan "  # type: ignore
                    f"**[{self.clan.name}]({self.clan.share_link})**. If you have deleted it by "
                    "mistake then first stop it and then start it again."
                )
                if check == 1
                else (
                    f"{detail} is already running in {self.interaction.channel.mention} for the clan "  # type: ignore
                    f"**[{self.clan.name}]({self.clan.share_link})**."
                )
            )

        await self.interaction.edit_original_message(embed=e)

    async def start_message(self, automation_type: str, update_time: str):
        assert self.interaction and self.clan

        e = discord.Embed(colour=0x4C9A48, timestamp=discord.utils.utcnow())
        e.title = self.clan.name
        e.url = self.clan.share_link
        e.add_field(name="Type", value=automation_type, inline=False)
        e.add_field(name="Channel", value=self.interaction.channel.mention, inline=False)  # type: ignore
        e.add_field(name="Update Time", value=update_time, inline=False)
        e.add_field(name="Enabled?", value="True <:green:770283297422835722>", inline=False)
        if automation_type in {
            "Clan Embed",
            "Clan Last Online Board",
            "Clan Trophies Board",
            "Clan Donation Board",
            "Clan Super Troops Board",
        }:
            e.add_field(
                name="**Note**",
                value="*You can delete this confirmation message\nbut please don't delete the **Board " "Message**.*",
            )
        if automation_type == "Clan War Feed" and self.clan.public_war_log is False:
            e.add_field(
                name="Important Note",
                value="Clan War Log is Private. **Normal War Updates won't be posted**.\n"
                "CWL War Updates will be posted when it will start.",
                inline=False,
            )
        if self.clan.badge:
            e.set_thumbnail(url=self.clan.badge.small)
        await self.interaction.followup.send(embed=e)

    async def get_clan(self) -> Optional[coc.Clan]:
        assert self.interaction
        try:
            assert self.clan_tag
            self.clan = await self.coc.get_clan(self.clan_tag)
        except coc.NotFound:
            await self.interaction.edit_original_message(content="Player not found.")
            return

    async def embed(self):
        assert self.clan and self.interaction
        query = """SELECT guild_id, message_id, channel_id FROM clan_embed WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Promotional Embed", 1)

        query = """INSERT INTO clan_embed (guild_id, channel_id, message_id, clan_tag, requirements, toggle) VALUES
                   ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                   channel_id = excluded.channel_id, message_id = excluded.message_id,clan_tag = excluded.clan_tag,
                   requirements = excluded.requirements, toggle = excluded.toggle
                """

        embed_message = await embed_update(self.clan, None)
        message = await self.interaction.channel.send(embed=embed_message)  # type: ignore
        await self.db.execute(
            query, self.interaction.guild_id, self.interaction.channel_id, message.id, self.clan.tag, None, True
        )
        await self.start_message("Clan Promotional Embed", "Per 1 Hour")

    async def clan_log(self):
        assert self.clan and self.interaction
        query = """SELECT channel_id FROM clan_member_log WHERE clan_tag = $1"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Member Logs")

        query = """INSERT INTO clan_member_log (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT
                   (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   clan_tag = excluded.clan_tag
                """

        if self.clan.tag not in self.bot.clan_member_logs_tags:
            self.bot.clan_member_logs_tags.append(self.clan.tag)
        await self.db.execute(query, self.interaction.guild_id, self.interaction.channel_id, self.clan.tag)
        await self.start_message("Clan Member Logs", "Maximum 3 Minutes")

    async def clan_games(self):
        assert self.clan and self.interaction
        query = """SELECT channel_id FROM clan_cg_board WHERE clan_tag = $1"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Games Board")

        query = """INSERT INTO clan_cg_board (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3) ON CONFLICT (clan_tag)
                   DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id, clan_tag =
                   excluded.clan_tag
                """

        if self.clan.tag not in self.bot.clan_games_tags:
            self.bot.clan_games_tags.append(self.clan.tag)
        await self.db.execute(query, self.interaction.guild_id, self.interaction.channel_id, self.clan.tag)
        await self.start_message("Clan Games Board", "Per 30 Minutes")

    async def war_feed(self):
        assert self.interaction and self.clan
        query = """SELECT channel_id FROM clan_war_feed WHERE clan_tag = $1"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan War Feed")

        query = """INSERT INTO clan_war_feed (guild_id, channel_id, clan_tag) VALUES ($1, $2, $3)
                   ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   clan_tag = excluded.clan_tag
                """

        await self.db.execute(query, self.interaction.guild_id, self.interaction.channel_id, self.clan.tag)
        await self.start_message("Clan War Feed", "Per 30 Minutes")

    async def donations(self):
        assert self.clan and self.interaction
        query = """SELECT channel_id FROM clan_donation_logs WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Donation Logs")

        query = """INSERT INTO clan_donation_logs (guild_id, channel_id, toggle, type, clan_tag, detailed) VALUES
                   ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = $1,
                   channel_id = excluded.channel_id, toggle = excluded.toggle, type = excluded.type,
                   clan_tag = excluded.clan_tag, detailed = excluded.detailed
                """

        await self.db.execute(
            query,
            self.interaction.guild_id,
            self.interaction.channel_id,
            True,
            "donation",
            self.clan.tag,
            "detailed",
        )
        if self.clan.tag not in self.bot.clan_donation_tags:
            self.bot.clan_donation_tags.append(self.clan.tag)
        await self.start_message("Clan Donation Logs", "Maximum 3 Minutes")

    async def boost(self):
        assert self.clan and self.interaction
        query = """SELECT channel_id FROM clan_super_troops_board WHERE clan_tag = $1 AND toggle IS TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Super Troops Board", 1)

        query = """INSERT INTO clan_super_troops_board (guild_id, channel_id, clan_tag, message_id, toggle) VALUES
                   ($1, $2, $3, $4, $5) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                    channel_id = excluded.channel_id, clan_tag = excluded.clan_tag, message_id = excluded.message_id,
                    toggle = TRUE
                """

        data = await super_troops_board(self.clan)
        message = await self.interaction.channel.send(embed=data)  # type: ignore
        await self.db.execute(
            query, self.interaction.guild_id, self.interaction.channel_id, self.clan.tag, message.id, True
        )
        await self.start_message("Clan Super Troops Board", "Per 2 Hours")

    async def last_online(self):
        assert self.clan and self.interaction
        query = """SELECT guild_id, channel_id, message_id FROM clan_last_online_board WHERE clan_tag = $1"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan Last Online Board", 1)

        query = """INSERT INTO clan_last_online_board (guild_id, channel_id, clan_tag, message_id)
                   VALUES ($1, $2, $3, $4) ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id,
                   channel_id = excluded.channel_id, clan_tag = excluded.clan_tag, message_id = excluded.message_id
                """

        data = await self.last_online_message(self.clan)
        message = await self.interaction.channel.send(embed=data)  # type: ignore
        if self.clan.tag not in self.bot.last_online_tags:
            self.bot.last_online_tags.append(self.clan.tag)
        await self.db.execute(query, self.interaction.guild_id, self.interaction.channel_id, self.clan.tag, message.id)
        await self.start_message("Clan Last Online Board", "Per 30 Minutes")

    async def donation_board(self):
        assert self.clan and self.interaction
        query = """SELECT channel_id FROM clan_donation_board WHERE clan_tag = $1"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if fetch and self.interaction.channel_id == fetch["channel_id"]:
            return await self.already_running_error("Clan donation board", 1)

        query = """INSERT INTO clan_donation_board (guild_id, channel_id, message_id, clan_tag) VALUES ($1, $2, $3, $4)
                   ON CONFLICT (clan_tag) DO UPDATE SET guild_id = excluded.guild_id, channel_id = excluded.channel_id,
                   message_id = excluded.message_id, clan_tag = excluded.clan_tag
                """

        donation_message = await donation_board(self, self.clan, 0)
        message = await self.interaction.channel.send(embed=donation_message)  # type: ignore
        await self.db.execute(query, self.interaction.guild_id, self.interaction.channel_id, message.id, self.clan.tag)
        await self.start_message("Clan Donation Board", "Per 1 Hour")
        if self.clan.tag not in self.bot.donation_board_tags:
            self.bot.donation_board_tags.append(self.clan.tag)

    async def clan_trophies(self):
        ...

    @app_commands.command(name='start', description='All commands related to start the automations')
    @app_commands.describe(types='Type of automation')
    @app_commands.describe(tag='Clan tag to start the automation')
    @app_commands.choices(
        types=[
            Choice(name='Clan Embed', value=1),
            Choice(name='Clan Log', value=2),
            Choice(name='Clan Games Board', value=3),
            Choice(name='War Feed', value=4),
            Choice(name='Donation Logs', value=5),
            Choice(name='Boost', value=6),
            Choice(name='Last Online', value=7),
            Choice(name='Donation Board', value=8),
        ]
    )
    async def start_command(self, interaction: discord.Interaction, types: Choice[int], tag: str):
        if isinstance(interaction.channel, discord.channel.DMChannel):
            return await interaction.response.send_message('This command can only be used in a server.')
        if interaction.channel and interaction.channel.type in ("news_thread", "public_thread", "private_thread"):
            return await interaction.edit_original_message(content="This command is not available in this channel.")

        if not interaction.user.guild_permissions.manage_guild:  # type: ignore
            return await interaction.response.send_message('You need the Manage Server permission to use this command.')

        self.interaction = interaction
        self.clan_tag = tag

        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)
            await self.get_clan()

            verify = await Verification.verify(self.interaction, self.clan)
            if not await verify.verification_check():
                return

        if types.value == 1:
            await self.embed()
        elif types.value == 2:
            await self.clan_log()
        elif types.value == 3:
            await self.clan_games()
        elif types.value == 4:
            await self.war_feed()
        elif types.value == 5:
            await self.donations()
        elif types.value == 6:
            await self.boost()
        elif types.value == 7:
            await self.last_online()
        elif types.value == 8:
            await self.donation_board()


async def setup(bot: ClashFreak):
    await bot.add_cog(StartCommands(bot))
