from __future__ import annotations

import contextlib
from typing import Optional

import coc
import discord
from discord import app_commands
from discord.app_commands import Choice
from discord.ext import commands

from bot import ClashFreak


class StopAppCommands(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot
        self.clan_tag: Optional[str] = None
        self.coc = bot.coc
        self.db = bot.db
        self.clan: Optional[coc.Clan] = None
        self.interaction: Optional[discord.Interaction] = None

    async def success_embed(self, type: str, channel: int) -> None:
        assert self.interaction and self.clan
        embed = discord.Embed(colour=0x4C9A48)
        embed.description = f"Stopped {type} in <#{channel}> for clan **[{self.clan.name}]({self.clan.share_link})**"

        if self.clan.badge:
            embed.set_author(name=self.clan.name, icon_url=self.clan.badge.url)
        await self.interaction.edit_original_message(embed=embed)

    async def not_found_error(self, type: str) -> None:
        assert self.interaction and self.clan
        embed = discord.Embed(colour=0xFF3333)
        embed.description = (
            f"No {type} is running in this server for clan **[{self.clan.name}]({self.clan.share_link})**"
        )

        if self.clan.badge:
            embed.set_author(name=self.clan.name, icon_url=self.clan.badge.url)
        await self.interaction.edit_original_message(embed=embed)

    async def get_clan(self) -> None:
        assert self.interaction
        try:
            assert self.clan_tag
            self.clan = await self.coc.get_clan(self.clan_tag)
        except coc.NotFound:
            await self.interaction.edit_original_message(content="Clan not found.")
            return

    async def embed(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_embed WHERE clan_tag=$1 AND toggle=TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan Promotional Embed")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Promotional Embed")

        query = """UPDATE clan_embed SET toggle = FALSE WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)
        await self.success_embed("Clan Promotional Embed", fetch["channel_id"])

    async def clan_log(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_member_log WHERE clan_tag = $1 AND channel_id IS NOT NULL"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan Member Logs")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Member Logs")

        query = """UPDATE clan_member_log SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)

        with contextlib.suppress(ValueError):
            self.bot.clan_member_logs_tags.remove(self.clan.tag)
        await self.success_embed("Clan Member Logs", fetch["channel_id"])

    async def clan_games(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_cg_board WHERE clan_tag = $1 AND channel_id IS NOT NULL"""
        fetch = await self.db.fetchrow(query, self.clan.tag)

        if not fetch:
            return await self.not_found_error("Clan Games Board")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Games Board")

        query = """UPDATE clan_cg_board SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)

        with contextlib.suppress(ValueError):
            self.bot.clan_games_tags.remove(self.clan.tag)
        await self.success_embed("Clan Games Board", fetch["channel_id"])

    async def war_feed(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_war_feed WHERE clan_tag = $1 AND channel_id IS NOT NULL"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan War Feed")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan War Feed")

        query_update = """UPDATE clan_war_feed SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query_update, self.clan.tag)
        await self.success_embed("Clan War Feed", fetch["channel_id"])

    async def donations(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_donation_logs WHERE clan_tag = $1 AND toggle = TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan Donation Logs")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Donation Logs")

        query = """UPDATE clan_donation_logs SET toggle = FALSE WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)

        with contextlib.suppress(ValueError):
            self.bot.clan_donation_tags.remove(self.clan.tag)
        await self.success_embed("Clan Donation Logs", fetch["channel_id"])

    async def boost(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_super_troops_board WHERE clan_tag = $1 AND toggle = TRUE"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan Super Troops Board")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Super Troops Board")

        query = """UPDATE clan_super_troops_board SET toggle = FALSE WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)
        await self.success_embed("Clan Super Troops Board", fetch["channel_id"])

    async def last_online(self):
        assert self.interaction and self.clan
        query = (
            """SELECT guild_id, channel_id FROM clan_last_online_board WHERE clan_tag = $1 AND channel_id IS NOT NULL"""
        )
        fetch = await self.db.fetchrow(query, self.clan.tag)

        if not fetch:
            return await self.not_found_error("Clan Last Online Board")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Last Online Board")

        query = """UPDATE clan_last_online_board SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)
        await self.success_embed("Clan Last Online Board", fetch["channel_id"])

    async def donation_board(self):
        assert self.interaction and self.clan
        query = """SELECT guild_id, channel_id FROM clan_donation_board WHERE clan_tag=$1 AND channel_id IS NOT NULL"""
        fetch = await self.db.fetchrow(query, self.clan.tag)
        if not fetch:
            return await self.not_found_error("Clan Donation Board")

        if self.interaction.guild_id != fetch["guild_id"]:
            return await self.not_found_error("Clan Donation Board")

        query = """UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"""
        await self.db.execute(query, self.clan.tag)

        with contextlib.suppress(ValueError):
            self.bot.donation_board_tags.remove(self.clan.tag)
        await self.success_embed("Clan Donation Board", fetch["channel_id"])

    async def trophies(self):
        ...

    @app_commands.command(name='stop', description='All commands related to stop the automations')
    @app_commands.describe(types='Type of automation')
    @app_commands.describe(tag='Clan tag to stop the automation')
    @app_commands.choices(
        types=[
            Choice(name='Clan Embed', value=1),
            Choice(name='Clan Log', value=2),
            Choice(name='Clan Games Board', value=3),
            Choice(name='War Feed', value=4),
            Choice(name='Donation Logs', value=5),
            Choice(name='Super Troops Board', value=6),
            Choice(name='Last Online', value=7),
            Choice(name='Donation Board', value=8),
        ]
    )
    async def stop_command(self, interaction: discord.Interaction, types: Choice[int], tag: str):
        if not isinstance(interaction.channel, discord.channel.TextChannel):
            raise commands.BadArgument('This command can only be used in a server text channel.')

        if not interaction.user.guild_permissions.manage_guild:  # type: ignore
            raise commands.BadArgument('You need the Manage Server permission to use this command.')

        self.interaction = interaction
        self.clan_tag = tag

        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)
            await self.get_clan()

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
    await bot.add_cog(StopAppCommands(bot))
