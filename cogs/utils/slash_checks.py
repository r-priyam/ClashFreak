from __future__ import annotations

import discord
from discord import app_commands

check_emojis = {True: '<a:a_tick:811552266943332372>', False: '<a:a_cross:811552265823060009>'}


def manage_guild():
    async def predicate(interaction: discord.Interaction) -> bool:
        if not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message(
                'This command can only be used in a server text channel.', ephemeral=True
            )
            return False

        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message(
                'You need the Manage Server permission to use this command.', ephemeral=True
            )
            return False
        return True

    return app_commands.check(predicate)


def start_permissions():
    async def check(interaction: discord.Interaction) -> bool:
        me = interaction.guild.me if interaction.guild is not None else interaction.client.user
        perms = interaction.channel.permissions_for(me)  # type: ignore

        if not perms.view_channel:
            await interaction.response.send_message(
                'I need the `View Channel` permission to execute this command.', ephemeral=True
            )
            return False

        if not all([perms.embed_links, perms.manage_messages, perms.use_external_emojis]):
            message = (
                f'I need the following permissions to run this command:\n{check_emojis[perms.embed_links]} '
                f'Embed links\n{check_emojis[perms.manage_messages]} Manage message\n'
                f'{check_emojis[perms.use_external_emojis]} Use external emojis\n\nAllow red ticked permission(s).'
            )
            await interaction.response.send_message(message, ephemeral=True)
            return False
        return True

    return app_commands.check(check)
