from __future__ import annotations

import re

import coc
from discord.ext import commands

tag_validator = re.compile("^#?([PYLQGRJCUV0289]{2,})+$")
negative_regex = re.compile(r"^-")


class PlayerTagConverter:
    @staticmethod
    async def convert(ctx, **kwargs):
        if len(kwargs) > 1:
            raise commands.BadArgument("Please give only one parameter. Not multiples!")

        if not kwargs:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(
                    "No account is linked to your profile. To link one please check `/help add base`."
                )
            return fetch["tag"]

        arg_type, value = list(kwargs.items())[0]

        if arg_type == "tag":
            if tag_validator.match(str(value.upper())):
                return value
            raise commands.BadArgument("I can't find a player with the provided tag! Please check your tag.")

        if arg_type == "position":
            if int(value) == 0:
                raise commands.BadArgument("Positions start from 1 not from 0")
            if negative_regex.match(str(value)):
                raise commands.BadArgument("Please provide the position in positive integer.")
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                player_tag = [n[0] for n in fetch][int(value) - 1]
            except IndexError:
                raise commands.BadArgument(f"No account is linked at position {value} in your profile.")
            return player_tag

        if arg_type == "user":
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, int(value))
            if not fetch:
                raise commands.BadArgument("No account is linked to the member.")
            return fetch["tag"]


class UserPlayer:
    @staticmethod
    async def convert(ctx, **kwargs):
        player_tag = await PlayerTagConverter().convert(ctx, **kwargs)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            raise commands.BadArgument("I can't find a player with the provided tag! Please check your tag.")
        return player


class ClanTagConverter:
    @staticmethod
    async def convert(ctx, data):
        arg_type, value = data

        if not arg_type and not value:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            query_channel = """SELECT clan_tag FROM channel_link WHERE channel_id = $1"""
            fetch_channel = await ctx.bot.db.fetchrow(query_channel, ctx.channel.id)
            if not fetch and not fetch_channel:
                raise commands.BadArgument(
                    f"No clan is linked to your profile or to this channel. To link one "
                    f"please check `{ctx.prefix}help add clan` or `{ctx.prefix}help link`."
                    f"To look for an individual clan please run `{ctx.prefix}"
                    f"{ctx.command.qualified_name} #ClanTag`"
                )
            return fetch["tag"] if fetch_channel is None else fetch_channel["clan_tag"]

        if arg_type == "tag":
            if tag_validator.match(str(value.upper())):
                return value
            raise commands.BadArgument("I can't find a clan with the provided tag! Please check your tag.")

        if arg_type == "position":
            if int(value) == 0:
                raise commands.BadArgument("Positions start from 1 not from 0")
            if negative_regex.match(str(value)):
                raise commands.BadArgument("Please provide the position in positive integer.")
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(value) - 1]
            except IndexError:
                raise commands.BadArgument(f"No account is linked at position {value} in your profile.")
            return clan_tag

        if type == "user":
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, int(value))
            if not fetch:
                raise commands.BadArgument("No clan is linked to the member.")
            return fetch["tag"]


class UserClan:
    @staticmethod
    async def convert(ctx, data):
        clan_tag = await ClanTagConverter().convert(ctx, data)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument("I can't find a clan with the provided tag! Please check your tag.")
        return clan
