from __future__ import annotations

import asyncpg
import coc
import discord
from coc.utils import correct_tag
from discord import app_commands
from discord.ext import commands

from bot import ClashFreak


class Add(app_commands.Group):
    def __init__(self, bot: ClashFreak):
        super().__init__(name='add', description='Commands related to adding a clan or player to profile')
        self.bot = bot
        self.db = bot.db

    @app_commands.command(description='Add a player to your profile')
    @app_commands.describe(tag='Player tag to add to profile')
    @app_commands.describe(token='API token from in game to verify player')
    async def player(self, interaction: discord.Interaction, tag: str, token: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            player = await self.bot.coc.get_player(tag)
        except coc.NotFound as e:
            raise commands.BadArgument('Player not found') from e

        verify = await self.bot.coc.verify_player_token(tag, token)
        if not verify:
            raise commands.BadArgument("Verification failed, please cross check your account API token!")

        query = """INSERT INTO players (guild_id, user_id, tag, player_name) VALUES($1, $2, $3, $4)
                   ON CONFLICT (tag) DO UPDATE SET user_id = excluded.user_id
                """
        await self.db.execute(query, interaction.guild_id, interaction.user.id, player.tag, player.name)
        embed = discord.Embed(
            description=f"Successfully linked **{player.name}** to your account!", colour=discord.Color.green()
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)

    @app_commands.command(description='Add a clan to your profile')
    @app_commands.describe(tag='Clan tag to add to profile')
    async def clan(self, interaction: discord.Interaction, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            clan = await self.bot.coc.get_clan(tag)
        except coc.NotFound as e:
            raise commands.BadArgument('Clan not found') from e

        query = "INSERT INTO clans (guild_id, user_id, tag, clan_name) VALUES($1, $2, $3, $4)"
        try:
            await self.db.execute(query, interaction.guild_id, interaction.user.id, clan.tag, clan.name)
        except asyncpg.exceptions.UniqueViolationError as e:
            raise commands.BadArgument('Clan already linked to your profile') from e

        embed = discord.Embed(
            description=f"Successfully linked **{clan.name}** to your account!", colour=discord.Color.green()
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)


class Remove(app_commands.Group):
    def __init__(self, bot: ClashFreak):
        super().__init__(name='remove', description='Commands related to removing a clan or player from profile')
        self.bot = bot
        self.db = bot.db

    @app_commands.command(description='Remove a player from your profile')
    @app_commands.describe(tag='Player tag to remove from profile')
    async def player(self, interaction: discord.Interaction, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        query = "DELETE FROM players where tag = $1 AND user_id = $2 RETURNING player_name"
        result = await self.db.fetchrow(query, correct_tag(tag), interaction.user.id)

        if not result:
            raise commands.BadArgument(f'{correct_tag(tag)} is not linked to your profile')

        embed = discord.Embed(
            description=f'Successfully removed **{result["player_name"]}-{correct_tag(tag)}** from your profile.',
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)

    @app_commands.command(description='Remove a clan from your profile')
    @app_commands.describe(tag='Clan tag to remove from profile')
    async def clan(self, interaction: discord.Interaction, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        query = "DELETE FROM clans where tag = $1 AND user_id = $2 RETURNING clan_name"
        result = await self.db.fetchrow(query, correct_tag(tag), interaction.user.id)

        if not result:
            raise commands.BadArgument(f'{correct_tag(tag)} is not linked to your profile')

        embed = discord.Embed(
            description=f'Successfully removed **{result["clan_name"]}-{correct_tag(tag)}** from your profile.',
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)


class ForceLink(app_commands.Group):
    def __init__(self, bot: ClashFreak):
        super().__init__(
            name='forcelink', description='Commands related to adding an account or clan forcefully to an user'
        )
        self.bot = bot
        self.db = bot.db

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if isinstance(interaction.user, discord.Member):
            if not interaction.user.guild_permissions.administrator:
                query = "SELECT profile_managing_role FROM guilds_config WHERE guild_id = $1"
                fetch = await self.db.fetchrow(query, interaction.guild_id)
                if not fetch:
                    await interaction.response.send_message('You don\'t permission to use this command', ephemeral=True)
                    return False

                if any(r.id == fetch["profile_managing_role"] for r in interaction.user.roles):
                    return True
            return True
        await interaction.response.send_message('This command can only be used in server', ephemeral=True)
        return False

    @app_commands.command(description='Add a player to user forcefully')
    @app_commands.describe(user='User to add the player to')
    @app_commands.describe(tag='Player tag to add')
    async def player(self, interaction: discord.Interaction, user: discord.Member, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            player = await self.bot.coc.get_player(tag)
        except coc.NotFound as e:
            raise commands.BadArgument('Player not found') from e

        query = "INSERT INTO players (guild_id, user_id, tag, player_name) VALUES($1, $2, $3, $4)"
        try:
            await self.db.execute(query, interaction.guild_id, user.id, player.tag, player.name)
        except asyncpg.exceptions.UniqueViolationError as e:
            raise commands.BadArgument(
                f"Player tag: {player.tag} is already linked to an user. If you think that it's"
                f" a mistake then contact the bot owner at support server."
            ) from e

        embed = discord.Embed(
            description=f"Force linked the player to user {user.mention}.",
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)

    @app_commands.command(description='Add a clan to user forcefully')
    @app_commands.describe(user='User to add the clan to')
    @app_commands.describe(tag='Clan tag to add')
    async def clan(self, interaction: discord.Interaction, user: discord.Member, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            clan = await self.bot.coc.get_clan(tag)
        except coc.NotFound as e:
            raise commands.BadArgument('Clan not found') from e

        query = "INSERT INTO clans (guild_id, user_id, tag, clan_name) VALUES($1, $2, $3, $4)"
        try:
            await self.db.execute(query, interaction.guild_id, user.id, clan.tag, clan.name)
        except asyncpg.exceptions.UniqueViolationError as e:
            raise commands.BadArgument('Clan already linked to user profile') from e

        embed = discord.Embed(
            description=f"Force linked the clan to user {user.mention}. Action carried out by "
            f"{interaction.user.mention}.",
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)


class ForceRemove(app_commands.Group):
    def __init__(self, bot: ClashFreak):
        super().__init__(
            name='forceremove', description='Commands related to removing player or clan forcefully from user'
        )
        self.bot = bot
        self.db = bot.db

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if isinstance(interaction.user, discord.Member):
            if not interaction.user.guild_permissions.administrator:
                query = "SELECT profile_managing_role FROM guilds_config WHERE guild_id = $1"
                fetch = await self.db.fetchrow(query, interaction.guild_id)
                if not fetch:
                    await interaction.response.send_message('You don\'t permission to use this command', ephemeral=True)
                    return False

                if any(r.id == fetch["profile_managing_role"] for r in interaction.user.roles):
                    return True
            return True
        await interaction.response.send_message('This command can only be used in server', ephemeral=True)
        return False

    @app_commands.command(description='Remove a player from user forcefully')
    @app_commands.describe(user='User to remove the player from')
    @app_commands.describe(tag='Player tag to remove')
    async def player(self, interaction: discord.Interaction, user: discord.Member, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        query = "DELETE FROM players where tag = $1 AND user_id = $2 RETURNING player_name"
        result = await self.db.fetchrow(query, correct_tag(tag), user.id)

        if not result:
            raise commands.BadArgument(f'{correct_tag(tag)} is not linked to your profile')

        embed = discord.Embed(
            description=f'Force removed **{result["player_name"]}-{correct_tag(tag)}** from {user.mention} profile.',
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)

    @app_commands.command(description='Remove a clan from user forcefully')
    @app_commands.describe(user='User to remove clan from')
    @app_commands.describe(tag='Clan tag to remove')
    async def clan(self, interaction: discord.Interaction, user: discord.Member, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        query = "DELETE FROM clans where tag = $1 AND user_id = $2 RETURNING clan_name"
        result = await self.db.fetchrow(query, correct_tag(tag), user.id)

        if not result:
            raise commands.BadArgument(f'{correct_tag(tag)} is not linked to {user.mention} profile')

        embed = discord.Embed(
            description=f'Force removed **{result["clan_name"]}-{correct_tag(tag)}** from {user.mention} profile.',
            colour=discord.Color.green(),
        ).set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)
        await interaction.edit_original_message(embed=embed)


class ProfileAppCommands(commands.Cog):
    def __init__(self, bot: ClashFreak) -> None:
        self.bot = bot
        self.bot.tree.add_command(Add(bot))
        self.bot.tree.add_command(Remove(bot))
        self.bot.tree.add_command(ForceLink(bot))
        self.bot.tree.add_command(ForceRemove(bot))


async def setup(bot: ClashFreak) -> None:
    await bot.add_cog(ProfileAppCommands(bot))
