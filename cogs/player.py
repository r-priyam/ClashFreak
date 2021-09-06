from __future__ import annotations

from typing import Optional

import coc
import discord
from discord.ext import commands
from discord.slash import slash_commands

from cogs.utils import checks, converters, player_helper
from cogs.utils.slash_converters import UserPlayer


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
        if ctx.command_type != "slash":
            embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
            msg = await ctx.send(embed=embed)
            self.message = await msg.edit(embed=player, view=self)
            return self

        self.message = await ctx.send(embed=player, view=self)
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
        self.bot = bot

    @property
    def display_emoji(self) -> discord.PartialEmoji:
        return discord.PartialEmoji(name="Barbarian", id=763014679139581953)

    @commands.command(aliases=["p"])
    @checks.start_required_perms()
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def player(self, ctx, *args, **kwargs):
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
        if ctx.command_type != "slash":
            player = await converters.UserPlayerConverter().convert(ctx, *args)
        else:
            player = await UserPlayer().convert(ctx, **kwargs)
        if not isinstance(player, coc.Player):
            return

        player_info = await player_helper.command_player(player)
        player_troops = await player_helper.player_troops(player)
        if player.clan:  # type: ignore
            clan = await self.bot.coc.get_clan(player.clan.tag)  # type: ignore
            player_clan = await player_helper.player_clan_detail(clan)
        else:
            player_clan = discord.Embed(title="**Oops**", description="Player isn't in a Clan!", colour=ctx.red)
        await PlayerInformation.send_message(ctx, player_info, player_clan, player_troops)

    @commands.command(aliases=["t", "units"])
    async def troops(self, ctx, *args, **kwargs):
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
        if ctx.command_type != "slash":
            player = await converters.UserPlayerConverter().convert(ctx, *args)
            message = await ctx.send(embed=embed)
            data = await player_helper.player_troops(player)
            await message.edit(embed=data)
            return

        player = await UserPlayer().convert(ctx, **kwargs)
        data = await player_helper.player_troops(player)
        await ctx.send(embed=data)

    @commands.command(aliases=["u"])
    async def upgrades(self, ctx, *args, **kwargs):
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
        if ctx.command_type != "slash":
            player = await converters.UserPlayerConverter().convert(ctx, *args)
            message = await ctx.send(embed=embed)
            data = await player_helper.player_troops_checker(player)
            await message.edit(embed=data)
            return

        player = await UserPlayer().convert(ctx, **kwargs)
        data = await player_helper.player_troops_checker(player)
        await ctx.send(embed=data)

    @slash_commands.slash(name="player")
    async def _player(self, ctx, **kwargs):
        await self.player(ctx, **kwargs)

    @slash_commands.slash(name="troops")
    async def _troops(self, ctx, **kwargs):
        await self.troops(ctx, **kwargs)

    @slash_commands.slash(name="upgrades")
    async def _upgrades(self, ctx, **kwargs):
        await self.upgrades(ctx, **kwargs)


def setup(bot):
    bot.add_cog(Player(bot))
