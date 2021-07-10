import re

import coc
import pytz
from cogs.utils.helper_classes import ClanWarLeagueHelper
from discord.ext import commands

negative_regex = re.compile(r"^-")
zero_regex = re.compile(r"^0")
position_regex = re.compile(r"\b(0*(?:[1-9][0-9]?|100))\b")
tag_validator = re.compile("^#?([PYLQGRJCUV0289]{2,})+$")
user_regex = re.compile(r'([0-9]{15,20})$|<@!?\d{15,21}?>')


class PlayerTagConverter(commands.Converter):
    async def convert(self, ctx, *args) -> coc.Player:
        if len(args) == 0:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No account is linked to your profile. To link one please check '
                                           f'`{ctx.prefix}help add base`. To look for an individual player please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #PlayerTag`')
            return fetch['tag']

        if negative_regex.match(args[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(args) == 1 and zero_regex.match(args[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.')

        if position_regex.match(args[0]):
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                player_tag = [n[0] for n in fetch][int(args[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No account is linked at position {args[0]} in your profile. '
                                           f'Run `{ctx.prefix}userinfo` to check the linked accounts position.')
            return player_tag

        if tag_validator.match(args[0].upper()):
            return args[0]

        if user_regex.match(args[0]):
            try:
                member = await commands.MemberConverter().convert(ctx, args[0])
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {args[0]} in this server.')

            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, member.id)
            if not fetch:
                raise commands.BadArgument(f'No account is linked to {member.mention}.')

            try:
                position = int(args[1])
            except IndexError:
                position = 1

            try:
                player_tag = [n[0] for n in fetch][position - 1]
            except IndexError:
                raise commands.BadArgument(f'No account is linked at position {position} in user profile. '
                                           f'Run `{ctx.prefix}userinfo` to check the linked accounts position.')
            return player_tag
        if len(args) > 0:
            try:
                member = await commands.MemberConverter().convert(ctx, ' '.join(args))
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {" ".join(args)} in this server.')

            if member:
                # try:
                #     position = args[-1]
                #     if not position_regex.match(position):
                #         position = 1
                # except IndexError:
                #     position = 1
                query = """SELECT tag FROM players WHERE user_id = $1"""
                fetch = await ctx.db.fetchrow(query, member.id)
                if not fetch:
                    raise commands.BadArgument(f'No account is linked to {member.mention}.')

                # try:
                #     player_tag = [n[0] for n in fetch][int(position) - 1]
                # except IndexError:
                #     raise commands.BadArgument(f'No account is linked at position {position} in user profile. '
                #                                f'Run `{ctx.prefix}userinfo` to check the linked accounts position.')

                return fetch['tag']

        raise commands.BadArgument(f'The given argument seems to be an invalid argument. Please run `{ctx.prefix}help '
                                   f'{ctx.command.qualified_name}` to see how to use this command.')


class ClanTagConverter(commands.Converter):
    async def convert(self, ctx, *args) -> coc.Clan:
        if len(args) == 0:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            query_channel = """SELECT clan_tag FROM channel_link WHERE channel_id = $1"""
            fetch_channel = await ctx.bot.db.fetchrow(query_channel, ctx.channel.id)
            if not fetch_channel:
                if not fetch:
                    raise commands.BadArgument(f'No clan is linked to your profile or to this channel. To link one '
                                               f'please check `{ctx.prefix}help add clan` or `{ctx.prefix}help link`.'
                                               f'To look for an individual clan please run `{ctx.prefix}'
                                               f'{ctx.command.qualified_name} #ClanTag`')
            return fetch['tag'] if fetch_channel is None else fetch_channel['clan_tag']

        if negative_regex.match(args[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(args) == 1 and zero_regex.match(args[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.')

        if position_regex.match(args[0]):
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(args[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {args[0]} in your profile. '
                                           f'Run `{ctx.prefix}userinfo` to check the linked clans position.')
            return clan_tag

        if tag_validator.match(args[0].upper()):
            return args[0]

        if user_regex.match(args[0]):
            try:
                member = await commands.MemberConverter().convert(ctx, args[0])
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {args[0]} in this server.')

            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, member.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to {member.mention}.')

            try:
                position = int(args[1])
            except IndexError:
                position = 1

            try:
                clan_tag = [n[0] for n in fetch][position - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {position} in user profile. '
                                           f'Run `{ctx.prefix}userinfo` to check the linked clans position.')

            return clan_tag

        if len(args) > 0:
            try:
                member = await commands.MemberConverter().convert(ctx, ' '.join(args))
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {" ".join(args)} in this server.')

            if member:
                query = """SELECT tag FROM players WHERE user_id = $1"""
                fetch = await ctx.db.fetchrow(query, member.id)
                if not fetch:
                    raise commands.BadArgument(f'No account is linked to {member.mention}.')
                return fetch['tag']

        raise commands.BadArgument(f'The given argument seems to be an invalid argument. Please run `{ctx.prefix}help '
                                   f'{ctx.command.qualified_name}` to see how to use this command.')


class UserPlayerConverter(commands.Converter):
    async def convert(self, ctx, *args) -> coc.Player:
        player_tag = await PlayerTagConverter().convert(ctx, *args)
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a player with the provided tag! Please check your tag.')

        if player:
            return player


class UserClanConverter(commands.Converter):
    async def convert(self, ctx, *args) -> coc.Clan:
        clan_tag = await ClanTagConverter().convert(ctx, *args)
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

        if clan:
            return clan


class UserActivityConverter(commands.Converter):
    async def convert(self, ctx, *args):
        tag = await ClanTagConverter().convert(ctx, *args)
        try:
            clan = await ctx.coc.get_clan(tag)
        except coc.NotFound:
            clan = None

        try:
            player = await ctx.coc.get_player(tag)
        except coc.NotFound:
            player = None

        if clan:
            if clan.member_count == 0:
                if player:
                    return player
            return clan

        if player:
            return player
        raise commands.BadArgument('I can\'t find any Clan or Player with the provided tag. Please check your tag.')


class ActivityBarConverter(commands.Converter):
    @staticmethod
    def change_time_to_offset(time_zone, times, change_type) -> list:
        if time_zone is not None:
            new_timezone = pytz.timezone(time_zone)
        else:
            new_timezone = pytz.timezone("UTC")
        if change_type == 'clan':
            timestamp_format = "%I:%M%p"
        else:
            timestamp_format = "%d %b"
        result = []
        for current_timestamp in times:
            result.append(current_timestamp.astimezone(new_timezone).strftime(timestamp_format))
        return result

    async def convert(self, ctx, *args):
        data = await UserActivityConverter().convert(ctx, *args)
        if isinstance(data, coc.Clan):
            query = """SELECT DATE_TRUNC('hour', recorded_at)::timestamptz, COUNT(DISTINCT player_tag) AS activity_rec
                       FROM clan_activity_tracker WHERE clan_tag = $1 AND recorded_at >= now() - INTERVAL '24 HOURS'
                       GROUP BY 1
                    """
            query_date = """SELECT date_trunc('hour', dd)::timestamptz FROM generate_series ( now() - INTERVAL
                            '24 HOURS', now(), '1 hour'::interval) dd
                         """
        elif isinstance(data, coc.Player):
            query = """SELECT DATE_TRUNC('day', recorded_at)::timestamptz, COUNT(player_tag) AS activity_rec FROM
                       clan_activity_tracker WHERE player_tag = $1 AND recorded_at >= now() - INTERVAL '30 DAYS'
                       GROUP BY 1
                    """
            query_date = """SELECT date_trunc('day', dd)::timestamptz FROM generate_series (now() - INTERVAL '30 DAYS',
                            now(), '1 day'::interval) dd
                         """

        fetch = await ctx.db.fetch(query, data.tag)
        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetchrow(query_user, ctx.author.id)

        date_chain = await ctx.db.fetch(query_date)

        value = []
        for date in [n[0] for n in date_chain]:
            value.append(activity_data.get(date, 0))

        try:
            zone = fetch_user['time_zone']
        except TypeError:
            zone = None
        if isinstance(data, coc.Clan):
            x = self.change_time_to_offset(zone, [n[0] for n in date_chain], 'clan')
        else:
            x = self.change_time_to_offset(zone, [n[0] for n in date_chain], 'player')
        y = value
        return x, y, data, zone


class ActivityLineConverter(commands.Converter):
    @staticmethod
    def change_time_to_offset(time_zone, times) -> list:
        if time_zone is not None:
            new_timezone = pytz.timezone(time_zone)
        else:
            new_timezone = pytz.timezone("UTC")
        result = []
        for current_timestamp in times:
            result.append(current_timestamp.astimezone(new_timezone))
        return result

    async def convert(self, ctx, *args):
        data = await UserActivityConverter().convert(ctx, *args)
        if isinstance(data, coc.Clan):
            query = """SELECT DATE_TRUNC('hour', recorded_at)::timestamptz, COUNT(DISTINCT player_tag) AS activity_rec
                       FROM clan_activity_tracker WHERE clan_tag = $1 AND recorded_at >= now() - INTERVAL '24 HOURS'
                       GROUP BY 1
                    """
            query_date = """SELECT date_trunc('hour', dd)::timestamptz FROM generate_series ( now() - INTERVAL
                            '24 HOURS', now(), '1 hour'::interval) dd
                         """
        elif isinstance(data, coc.Player):
            query = """SELECT DATE_TRUNC('day', recorded_at)::timestamptz, COUNT(player_tag) AS activity_rec FROM
                       clan_activity_tracker WHERE player_tag = $1 AND recorded_at >= now() - INTERVAL '30 DAYS'
                       GROUP BY 1
                    """
            query_date = """SELECT date_trunc('day', dd)::timestamptz FROM generate_series (now() - INTERVAL '30 DAYS',
                            now(), '1 day'::interval) dd
                         """

        fetch = await ctx.db.fetch(query, data.tag)
        activity_data = {n["date_trunc"]: n["activity_rec"] for n in fetch}

        query_user = "SELECT time_zone FROM users_config WHERE user_id = $1"
        fetch_user = await ctx.db.fetchrow(query_user, ctx.author.id)

        date_chain = await ctx.db.fetch(query_date)

        value = []
        for date in [n[0] for n in date_chain]:
            value.append(activity_data.get(date, 0))

        try:
            zone = fetch_user['time_zone']
        except TypeError:
            zone = None
        x = self.change_time_to_offset(zone, [n[0] for n in date_chain])
        y = value
        return x, y, data, zone


class ClanConverter(commands.Converter):
    async def convert(self, ctx, clan_tag) -> coc.Clan:
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

        if clan:
            return clan
        raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')


class PlayerConverter(commands.Converter):
    async def convert(self, ctx, player_tag) -> coc.Clan:
        try:
            player = await ctx.coc.get_player(player_tag)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a player with the provided tag! Please check your tag.')

        if player:
            return player
        raise commands.BadArgument('I can\'t find a player with the provided tag! Please check your tag.')


class ClanWarLeagueWar(commands.Converter):
    async def convert(self, ctx, clan_tag) -> coc.wars.ClanWar:
        try:
            war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_war)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

        if war is None:
            war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            if not war.is_cwl:
                raise commands.BadArgument('Clan is currently not in CWL.')
            if war is not None:
                return war
            raise commands.BadArgument('It appears that clan is currently not in CWL. If entered just now then run the '
                                       'command after sometime.')
        if war.state == 'notInWar':
            raise commands.BadArgument('It appears that clan is currently not in CWL. If entered just now then run the '
                                       'command after sometime.')

        if not war.is_cwl:
            raise commands.BadArgument('Clan is currently not in CWL.')
        if war:
            cwl_details = ClanWarLeagueHelper.cwl_data(ctx, war)
            if await cwl_details.round_number == 6 and war.state == 'warEnded':
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                return war
            return war
        raise commands.BadArgument('It appears that clan is currently not in CWL. If entered just now then run the '
                                   'command after sometime.')


class UserWarConverter(commands.Converter):
    async def convert(self, ctx, *args) -> coc.wars.ClanWar:
        clan_tag = await ClanTagConverter().convert(ctx, *args)

        try:
            war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

        if war is None:
            raise commands.BadArgument('Looks like clan is currently not in a war.')
        if war.is_cwl:
            raise commands.BadArgument('It appears that clan is currently in Clan War League. '
                                       f'Please check `{ctx.prefix}help cwl` for it.')
        if war:
            if war.state == 'notInWar':
                raise commands.BadArgument('Looks like clan is currently not in a war.')
            return war


class ClanWarLeagueGroup(commands.Converter):
    async def convert(self, ctx, clan_tag) -> coc.wars.ClanWar:
        try:
            group = await ctx.coc.get_league_group(clan_tag, cwl_round=coc.WarRound.current_war)
        except coc.NotFound:
            raise commands.BadArgument('It appears that clan is currently not in CWL. If entered just now then run the '
                                       'command after sometime.')
        if group:
            if group.state == 'preparation':
                raise commands.BadArgument('Clan War League group is currently in Preparation Day!')
            return group
        raise commands.BadArgument('It appears that clan is currently not in CWL. If entered just now then run the '
                                   'command after sometime.')


class UserClanWarLeagueConverter(commands.Converter):
    async def convert(self, ctx, *args):
        clan_tag = await ClanTagConverter().convert(ctx, *args)
        war = await ClanWarLeagueWar().convert(ctx, clan_tag)
        return war


class UserClanWarLeagueGroupConverter(commands.Converter):
    async def convert(self, ctx, *args):
        clan_tag = await ClanTagConverter().convert(ctx, *args)
        group = await ClanWarLeagueGroup().convert(ctx, clan_tag)
        clan = await ClanConverter().convert(ctx, clan_tag)
        return group, clan


class TournamentConverter(commands.Converter):
    async def convert(self, ctx, argument):
        if not argument.isdigit():
            raise commands.BadArgument(f'Looks like an invalid argument. Please check how to use command by running '
                                       f'`{ctx.prefix}help {ctx.command.qualified_name}`')
        query = """SELECT * FROM tournaments WHERE id = $1 AND guild_id = $2 AND active IS TRUE"""
        fetch = await ctx.db.fetch(query, int(argument), ctx.guild.id)
        if not fetch:
            raise commands.BadArgument(f"I can't find any tournament running in this server for the `ID: {argument}`")

        if fetch:
            return True, int(argument)
        raise commands.BadArgument(f'Looks like an invalid argument. Please check how to use command by running '
                                   f'`{ctx.prefix}help {ctx.command.qualified_name}`')
