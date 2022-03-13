from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING, Optional

import coc
import discord
from discord import app_commands
from discord.ext import commands

from cogs.utils import checks, converters, player_helper

if TYPE_CHECKING:
    from bot import ClashFreak


class PlayerInformation(discord.ui.View):
    def __init__(self, ctx, player, player_clan, player_troops):
        super().__init__(timeout=300)
        self.ctx: commands.Context = ctx
        self.message: Optional[discord.Message] = None
        self.player_embed: Optional[discord.Embed] = player
        self.clan_embed: Optional[discord.Embed] = player_clan
        self.player_troops_embed: Optional[discord.Embed] = player_troops

    async def on_timeout(self) -> None:
        if self.message:
            with contextlib.suppress(discord.HTTPException):
                await self.message.edit(view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user and interaction.user.id in (*self.ctx.bot.owner_ids, self.ctx.author.id):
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
    async def send_message(cls, ctx, player, player_clan, player_troops):
        self = cls(ctx, player, player_clan, player_troops)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        self.message = await msg.edit(embed=player, view=self)
        return self


class AppPlayerCommand(discord.ui.View):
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


class Player(commands.Cog):
    """All the commands related to a player

    **`{prefix}player`**
    Tells you about the player, player clan and player troops

    **`{prefix}troops`**
    Tells you about the player all laboratory items and heroes

    **`{prefix}upgrades`**
    Tells you about the upgradable laboratory items and heroes
    """

    def __init__(self, bot):
        self.bot: ClashFreak = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="Barbarian", id=763014679139581953)

    async def handle_player_command_args(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if (None, None, None) == (tag, position, member):
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                await interaction.edit_original_message(content="You need to register a player first.")
                return
            return fetch["tag"]

        if position:
            if position < 0 or position == 0:
                await interaction.edit_original_message(content="Position must be greater than 0.")
                return
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                await interaction.edit_original_message(content="You need to register a player first.")
                return
            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError:
                await interaction.edit_original_message(content="Position out of range.")
            else:
                return player_tag
        if tag:
            return tag
        if member:
            fetch = await self.bot.db.fetchrow(f"SELECT tag FROM players WHERE user_id = {interaction.user.id}")
            if not fetch:
                await interaction.edit_original_message(content="You need to register a player first.")
                return
            return fetch["tag"]

    async def get_player(self, interaction: discord.Interaction, player_tag: str) -> Optional[coc.Player]:
        try:
            player = await self.bot.coc.get_player(player_tag)
        except coc.NotFound:
            await interaction.edit_original_message(content="Player not found.")
            return
        else:
            return player

    @app_commands.command(name="player", description="Tells you about the player, player clan and player troops.")
    @app_commands.describe(position="Database Position")
    @app_commands.describe(tag="Player Tag")
    @app_commands.describe(member="Discord Member")
    async def command_player(
        self,
        interaction: discord.Interaction,
        position: Optional[int] = None,
        tag: Optional[str] = None,
        member: Optional[discord.Member] = None,
    ):
        if not interaction.response.is_done():
            await interaction.response.defer(thinking=True)

        if None not in (tag, position, member):
            await interaction.edit_original_message(content="You can only use one of those at a time.")
            return

        player_tag = await self.handle_player_command_args(interaction, position, tag, member)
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
            await AppPlayerCommand.send_message(interaction, player_info, player_clan, player_troops)

    @commands.command(aliases=["p"])
    @checks.start_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def player(self, ctx, *args):
        """Tells you about the player, player clan and player troops.
        React on bot reactions to get the player clan and troops information respectively.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}player`
        <:02:813801187992141824>`{prefix}player #2RUYVJVU`
        <:03:813801187882172466>`{prefix}player Nick_`
        <:04:813801188809375764>`{prefix}player @Nick_#8044`
        <:05:813801189417156638>`{prefix}player 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        player = await converters.UserPlayerConverter().convert(ctx, *args)
        if not isinstance(player, coc.Player):
            return

        player_info = await player_helper.command_player(player)
        player_troops = await player_helper.player_troops(player)
        if player.clan:
            clan = await self.bot.coc.get_clan(player.clan.tag)
            player_clan = await player_helper.player_clan_detail(clan)
        else:
            player_clan = discord.Embed(title="**Oops**", description="Player isn't in a Clan!", colour=ctx.red)
        await PlayerInformation.send_message(ctx, player_info, player_clan, player_troops)

    @commands.command(aliases=["t", "units"])
    async def troops(self, ctx, *args):
        """Tells you about the player all laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Clan Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}troops`
        <:02:813801187992141824>`{prefix}troops #2RUYVJVU`
        <:03:813801187882172466>`{prefix}troops Nick_`
        <:04:813801188809375764>`{prefix}troops @Nick_#8044`
        <:05:813801189417156638>`{prefix}troops 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        player = await converters.UserPlayerConverter().convert(ctx, *args)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops(player)
        return await message.edit(embed=data)

    @commands.command(aliases=["u"])
    async def upgrades(self, ctx, *args):
        """Tells you about the upgradable laboratory items and heroes.

        **Arguments**
        <:01:813758721908932619>`No argument (If you have linked an account).`
        <:02:813758669677658182>`Player Tag`
        <:03:813757506664136766>`User Name`
        <:04:813745302690988042>`User Mention`
        <:05:813745275503640646>`Database Position`
        **Any of the above mentioned is a valid argument.**

        **Example**
        <:01:813801187727245422>`{prefix}upgrades`
        <:02:813801187992141824>`{prefix}upgrades #2RUYVJVU`
        <:03:813801187882172466>`{prefix}upgrades Nick_`
        <:04:813801188809375764>`{prefix}upgrades @Nick_#8044`
        <:05:813801189417156638>`{prefix}upgrades 2`

        Wondering what's `Database Position`? Run `{prefix}help database` for the help.
        """
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        player = await converters.UserPlayerConverter().convert(ctx, *args)
        message = await ctx.send(embed=embed)
        data = await player_helper.player_troops_checker(player)
        return await message.edit(embed=data)


def setup(bot):
    bot.add_cog(Player(bot))
