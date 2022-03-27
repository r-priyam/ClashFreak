from __future__ import annotations

from typing import Optional

import coc
import discord
from coc import utils
from discord.ext import commands

from .bot import ClashFreak


class Cog(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot
        self.db = bot.db
        self.coc = bot.coc

    async def get_player(self, player_tag: str) -> coc.Player:
        try:
            player = await self.coc.get_player(player_tag)
            return player
        except coc.NotFound as exc:
            raise commands.BadArgument("Player not found for the tag provided.") from exc

    async def get_clan(self, clan_tag: str) -> coc.Clan:
        try:
            clan = await self.coc.get_clan(clan_tag)
            return clan
        except coc.NotFound as exc:
            raise commands.BadArgument("Clan not found for the tag provided.") from exc

    async def get_war(self, clan_tag: str) -> coc.wars.ClanWar:
        try:
            war = await self.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        except coc.NotFound as exc:
            raise commands.BadArgument("Clan not found for the tag provided.") from exc
        except coc.PrivateWarLog as exc:
            raise commands.BadArgument("Clan war loh private.") from exc
        else:
            if not war:
                raise commands.BadArgument("Clan is not in war.")
            if war.is_cwl:
                raise commands.BadArgument("Clan is in CWL. Please use `/cwl` command instead.")
            # just an extra check to make sure the clan is in war
            if war.state == 'notInWar':
                raise commands.BadArgument("Clan is not in war.")
            return war

    async def parse_player_tag(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ) -> str:
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if tag and position and member:
            raise commands.BadArgument("Please only fill one option at a time.")
        if not tag and not position and not member:
            fetch = await self.db.fetchrow("SELECT tag FROM players WHERE user_id = $1", interaction.user.id)
            if not fetch:
                raise commands.BadArgument("You need to link a player first to run this command without argument.")
            return fetch["tag"]
        elif tag:
            if not utils.is_valid_tag(tag):
                raise commands.BadArgument("Invalid player tag provided.")
            return tag
        elif position:
            if position < 0 or position == 0:
                raise commands.BadArgument("Position must be greater than `0`.")
            fetch = await self.db.fetchrow("SELECT tag FROM players WHERE user_id = $1", interaction.user.id)
            if not fetch:
                raise commands.BadArgument("You need to link a player first to run this command without argument.")
            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError as e:
                raise commands.BadArgument("Position is out of range.") from e
            else:
                return player_tag
        else:
            assert member
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {member.id}")
            if not fetch:
                raise commands.BadArgument(f'No player is linked for {member.mention}!')
            return fetch["tag"]

    async def parse_clan_tag(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ) -> str:
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if tag and position and member:
            raise commands.BadArgument("Please only fill one option at a time.")

        if not tag and not position and not member:
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a clan first to run this command without argument.')
            return fetch["tag"]
        elif tag:
            if not utils.is_valid_tag(tag):
                raise commands.BadArgument("Invalid clan tag provided.")
            return tag
        elif position:
            if position < 0 or position == 0:
                raise commands.BadArgument('Position must be greater than `0`')

            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a clan first to run this command without arguments.')

            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError as e:
                raise commands.BadArgument('Position is out of range.') from e
            else:
                return player_tag
        else:
            assert member
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM clans WHERE user_id = {member.id}")
            if not fetch:
                raise commands.BadArgument(f'No clan is linked for {member.mention}!')
            return fetch["tag"]
