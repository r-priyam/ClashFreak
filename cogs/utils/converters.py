import re

import coc
from discord.ext import commands

negative_regex = re.compile(r"^-")
zero_regex = re.compile(r"^0")
position_regex = re.compile(r"^[1-9][0-9]?$|^100$")
tag_validator = re.compile("^#?([PYLQGRJCUV0289]{2,})+$")
user_regex = re.compile(r'([0-9]{15,20})$|<@!?\d{15,21}?>')


class ClanConverter(commands.Converter):
    async def convert(self, ctx, clan_tag) -> coc.Clan:
        try:
            clan = await ctx.coc.get_clan(clan_tag)
        except coc.NotFound:
            raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')
        except coc.Maintenance:
            raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
        except coc.GatewayError:
            raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime. '
                                       'If this persists then report at support server.')
        if clan:
            return clan


class UserPlayerConverter(commands.Converter):
    async def convert(self, ctx, *argument) -> coc.Player:
        if len(argument) == 0:
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No account is linked to your profile. To link one please check '
                                           f'{ctx.prefix}help profile. To look for an individual player please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #PlayerTag`')
            try:
                return await ctx.coc.get_player(fetch['tag'])
            except coc.NotFound:
                raise commands.BadArgument('I found a player tag in my database but seems that player doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            try:
                return await ctx.coc.get_player(argument[0])
            except coc.NotFound:
                raise commands.BadArgument('I can\'t find a player with the provided tag! Please check your tag.')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if position_regex.match(argument[0]):
            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                player_tag = [n[0] for n in fetch][int(argument[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No account is linked at position {argument[0]} in your profile. '
                                           f'Run {ctx.prefix}userinfo to check the accounts position.')

            try:
                return await ctx.coc.get_player(player_tag)
            except coc.NotFound:
                raise commands.BadArgument('I found a player tag in my database but seems that player doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if user_regex.match(argument[0]):
            try:
                member = await commands.MemberConverter().convert(ctx, argument[0])
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {argument[0]} in this server.')

            query = """SELECT tag FROM players WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, member.id)
            if not fetch:
                raise commands.BadArgument(f'No account is linked to {member.mention}.')

            try:
                player_tag = [n[0] for n in fetch][int(argument[1]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No account is linked at position {argument[0]} in user profile. '
                                           f'Run `{ctx.prefix}userinfo user` to check the accounts position.')
            try:
                return await ctx.coc.get_player(player_tag)
            except coc.NotFound:
                raise commands.BadArgument('I found a player tag in my database but seems that player doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}player`\n'
                                   f'• `{ctx.prefix}player User`\n'
                                   f'• `{ctx.prefix}player PlayerTag`\n'
                                   f'• `{ctx.prefix}player DbPosition`\n')


class UserClanConverter(commands.Converter):
    async def convert(self, ctx, *argument) -> coc.Clan:
        if len(argument) == 0:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to your profile. To link one please check '
                                           f'{ctx.prefix}help profile. To look for an individual clan please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`')
            try:
                return await ctx.coc.get_clan(fetch['tag'])
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            try:
                return await ctx.coc.get_clan(argument[0])
            except coc.NotFound:
                raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if position_regex.match(argument[0]):
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(argument[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument} in your profile. '
                                           f'Run {ctx.prefix}userinfo to check the clans position.')

            try:
                return await ctx.coc.get_clan(clan_tag)
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')

        if user_regex.match(argument[0]):
            try:
                member = await commands.MemberConverter().convert(ctx, argument[0])
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {argument[0]} in this server.')

            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, member.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to {member.mention}.')

            try:
                clan_tag = [n[0] for n in fetch][int(argument[1]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument[0]} in user profile. '
                                           f'Run `{ctx.prefix}userinfo user` to check the clans position.')

            try:
                return await ctx.coc.get_clan(clan_tag)
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')
            except coc.Maintenance:
                raise commands.BadArgument('Seems that clash API is under maintenance? Please try after it ends!')
            except coc.GatewayError:
                raise commands.BadArgument('Something went wrong with the API request. Please try again after sometime.'
                                           ' If this persists then report at support server.')
        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name}            `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} User       `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} ClanTag    `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} DbPosition `\n'
                                   f'**DbPosition must be in between of 1 to 100**')


class UserWarConverter(commands.Converter):
    async def convert(self, ctx, *argument) -> coc.WarClan:
        if len(argument) == 0:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to your profile. To link one please check '
                                           f'{ctx.prefix}help profile. To look for an individual clan please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`')
            try:
                war = await ctx.coc.get_current_war(fetch['tag'], cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')

            if war is None:
                raise commands.BadArgument('Looks like clan is currently not in a war.')
            if war.is_cwl:
                raise commands.BadArgument('It appears that clan is currently in Clan War League. '
                                           f'Please check {ctx.prefix}help cwl for it.')
            if war:
                if war.state == 'notInWar':
                    raise commands.BadArgument('Looks like clan is currently not in a war.')
                return war

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            try:
                war = await ctx.coc.get_current_war(argument[0], cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

            if war is None:
                raise commands.BadArgument('Looks like clan is currently not in a war.')
            if war.is_cwl:
                raise commands.BadArgument('It appears that clan is currently in Clan War League. '
                                           f'Please check {ctx.prefix}help cwl for it.')
            if war:
                if war.state == 'notInWar':
                    raise commands.BadArgument('Looks like clan is currently not in a war.')
                return war

        if position_regex.match(argument[0]):
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(argument[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument} in your profile. '
                                           f'Run {ctx.prefix}userinfo to check the clans position.')

            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')

            if war is None:
                raise commands.BadArgument('Looks like clan is currently not in a war.')
            if war.is_cwl:
                raise commands.BadArgument('It appears that clan is currently in Clan War League. '
                                           f'Please check {ctx.prefix}help cwl for it.')
            if war:
                if war.state == 'notInWar':
                    raise commands.BadArgument('Looks like clan is currently not in a war.')
                return war

        if user_regex.match(argument[0]):
            try:
                member = await commands.MemberConverter().convert(ctx, argument[0])
            except commands.errors.MemberNotFound:
                raise commands.BadArgument(f'I can\'t find any member for the {argument[0]} in this server.')

            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, member.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to {member.mention}.')

            try:
                clan_tag = [n[0] for n in fetch][int(argument[1]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument[0]} in user profile. '
                                           f'Run `{ctx.prefix}userinfo user` to check the clans position.')

            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise commands.BadArgument('I found a clan tag in my database but seems that clan doesn\'t exist '
                                           'now. If you think that it\'s a mistake then please contact the bot '
                                           'owner at support server!')

            if war is None:
                raise commands.BadArgument('Looks like clan is currently not in a war.')
            if war.is_cwl:
                raise commands.BadArgument('It appears that clan is currently in Clan War League. '
                                           f'Please check {ctx.prefix}help cwl for it.')
            if war:
                if war.state == 'notInWar':
                    raise commands.BadArgument('Looks like clan is currently not in a war.')
                return war

        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name}            `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} User       `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} ClanTag    `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} DbPosition `\n'
                                   f'**DbPosition must be in between of 1 to 100**')
