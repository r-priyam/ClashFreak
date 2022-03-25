from __future__ import annotations

import contextlib
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from cogs.utils import player_helper
from core import ClashFreak, Cog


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
    async def player_info(self, interaction: discord.Interaction, _) -> None:
        await interaction.response.edit_message(embed=self.player_embed)

    @discord.ui.button(label="Clan", style=discord.ButtonStyle.gray, emoji="<:clan_castle:761846013623009290>")
    async def player_clan(self, interaction: discord.Interaction, _) -> None:
        await interaction.response.edit_message(embed=self.clan_embed)

    @discord.ui.button(label="Troops", style=discord.ButtonStyle.gray, emoji="<:barracks:773511808173473843>")
    async def player_troops(self, interaction: discord.Interaction, _) -> None:
        await interaction.response.edit_message(embed=self.player_troops_embed)

    @classmethod
    async def send_message(cls, interaction: discord.Interaction, player, player_clan, player_troops):
        self = cls(interaction, player, player_clan, player_troops)
        await interaction.edit_original_message(embed=player, view=self)
        return self


class PlayerAppCommands(Cog):
    @app_commands.command(description="Tells you about the player, player clan and player troops.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def player(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_player_tag(interaction, tag, position, member)
        player = await self.get_player(player_tag)
        player_info = await player_helper.command_player(player)
        player_troops = await player_helper.player_troops(player)
        if player.clan:
            clan = await self.bot.coc.get_clan(player.clan.tag)
            player_clan = await player_helper.player_clan_detail(clan)
        else:
            player_clan = discord.Embed(title="Oops", description="Player isn't in Clan!", colour=discord.Color.red())
        await PlayerView.send_message(interaction, player_info, player_clan, player_troops)

    @app_commands.command(description="Tells you about the player all laboratory items and heroes.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def troops(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_player_tag(interaction, tag, position, member)
        player = await self.get_player(player_tag)
        data = await player_helper.player_troops(player)
        await interaction.edit_original_message(embed=data)

    @app_commands.command(description="Tells you about the upgradable laboratory items and heroes.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def upgrades(
        self,
        interaction: discord.Interaction,
        tag: Optional[str] = None,
        position: Optional[int] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            raise commands.BadArgument('You can only use one of those at a time.')

        player_tag = await self.parse_player_tag(interaction, tag, position, member)
        player = await self.get_player(player_tag)
        data = await player_helper.player_troops_checker(player)
        await interaction.edit_original_message(embed=data)


async def setup(bot: ClashFreak) -> None:
    await bot.add_cog(PlayerAppCommands(bot))
