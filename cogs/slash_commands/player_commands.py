from __future__ import annotations

import contextlib
from typing import Optional

import coc
import discord
from discord import app_commands
from discord.ext import commands

from bot import ClashFreak
from cogs.utils import player_helper


class PlayerView(discord.ui.View):
    def __init__(self, interaction, player, player_clan, player_troops):
        super().__init__(timeout=300)
        self.interaction: discord.Interaction = interaction
        self.player_embed: Optional[discord.Embed] = player
        self.clan_embed: Optional[discord.Embed] = player_clan
        self.player_troops_embed: Optional[discord.Embed] = player_troops

    async def on_timeout(self) -> None:
        with contextlib.suppress(discord.HTTPException):
            await self.interaction.edit_original_message(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.interaction.user.id:
            return True
        await interaction.response.send_message("These buttons can't be controlled by you, sorry!", ephemeral=True)
        return False

    @discord.ui.button(label="Info", style=discord.ButtonStyle.gray, emoji="\N{INFORMATION SOURCE}")
    async def player_info(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.player_embed)

    @discord.ui.button(label="Clan", style=discord.ButtonStyle.gray, emoji="<:clan_castle:761846013623009290>")
    async def player_clan(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.clan_embed)

    @discord.ui.button(label="Troops", style=discord.ButtonStyle.gray, emoji="<:barracks:773511808173473843>")
    async def player_troops(self, _, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.player_troops_embed)

    @classmethod
    async def send_message(cls, interaction: discord.Interaction, player, player_clan, player_troops):
        self = cls(interaction, player, player_clan, player_troops)
        await interaction.edit_original_message(embed=player, view=self)
        return self


class PlayerAppCommands(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot

    async def parse_command_args(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if (None, None, None) == (tag, position, member):
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a player first to run this command without arguments.')

            return fetch["tag"]

        if position:
            if position < 0 or position == 0:
                raise commands.BadArgument('Position must be greater than `0`')

            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a player first to run this command without arguments.')

            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError as e:
                raise commands.BadArgument('Position is out of range.') from e
            else:
                return player_tag

        if tag:
            return tag
        if member:
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                raise commands.BadArgument('You need to link a player first to run this command without arguments.')

            return fetch["tag"]

    async def get_player(self, interaction: discord.Interaction, player_tag: str) -> Optional[coc.Player]:
        try:
            player = await self.bot.coc.get_player(player_tag)
        except coc.NotFound:
            await interaction.edit_original_message(content="Player not found for the tag provided.")
            return
        else:
            return player

    @app_commands.command(description="Tells you about the player, player clan and player troops.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def player(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_command_args(interaction, position, tag, member)
        if player_tag:
            player = await self.get_player(interaction, player_tag)
            player_info = await player_helper.command_player(player)
            player_troops = await player_helper.player_troops(player)
            if player.clan:
                clan = await self.bot.coc.get_clan(player.clan.tag)
                player_clan = await player_helper.player_clan_detail(clan)
            else:
                player_clan = discord.Embed(
                    title="Oops", description="Player isn't in Clan!", colour=discord.Color.red()
                )
            await PlayerView.send_message(interaction, player_info, player_clan, player_troops)

    @app_commands.command(description="Tells you about the player all laboratory items and heroes.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def troops(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_command_args(interaction, position, tag, member)
        if player_tag:
            player = await self.get_player(interaction, player_tag)
            data = await player_helper.player_troops(player)
            await interaction.edit_original_message(embed=data)

    @app_commands.command(description="Tells you about the upgradable laboratory items and heroes.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def upgrades(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_command_args(interaction, position, tag, member)
        if player_tag:
            player = await self.get_player(interaction, player_tag)
            data = await player_helper.player_troops_checker(player)
            await interaction.edit_original_message(embed=data)


async def setup(bot: ClashFreak) -> None:
    await bot.add_cog(PlayerAppCommands(bot))
