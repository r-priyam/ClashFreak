import re

import coc
from discord.ext import commands

from cogs.utils import emojis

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

        if clan:
            return clan
        raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')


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

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            try:
                return await ctx.coc.get_player(argument[0])
            except coc.NotFound:
                raise commands.BadArgument('I can\'t find a player with the provided tag! Please check your tag.')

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

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            try:
                return await ctx.coc.get_clan(argument[0])
            except coc.NotFound:
                raise commands.BadArgument('I can\'t find a clan with the provided tag! Please check your tag.')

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

        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name}            `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} User       `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} ClanTag    `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} DbPosition `\n'
                                   f'**DbPosition must be in between of 1 to 100**')


class UserWarConverter(commands.Converter):
    async def convert(self, ctx, *argument) -> coc.wars.ClanWar:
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
                                           f'Please check `{ctx.prefix}help cwl` for it.')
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
                                           f'Please check `{ctx.prefix}help cwl` for it.')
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
                                           f'Please check `{ctx.prefix}help cwl` for it.')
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
                                           f'Please check `{ctx.prefix}help cwl` for it.')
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


class ClanWarLeagueHelper:
    def __init__(self, ctx, war, war_tags=None) -> None:
        self.ctx = ctx
        self.war = war
        self._war_tags = war_tags

    @classmethod
    def cwl_data(cls, ctx, war, war_tags: list = None):
        if not war_tags:
            return cls(ctx, war)
        return cls(ctx, war, war_tags)

    @property
    def opponent_tag(self) -> str:
        return self.war.opponent.tag

    @property
    def war_tags(self) -> list:
        tags = []
        try:
            tags.extend(tags for war_tags in self.war.league_group.rounds for tags in war_tags)
        except AttributeError:
            if self._war_tags:
                tags.extend(self._war_tags)
        return tags

    @property
    async def league_wars(self) -> list:
        wars = []
        async for war in self.ctx.coc.get_league_wars(war_tags=self.war_tags, clan_tag=self.war.clan.tag):
            wars.append(war)
        return wars

    @property
    async def _opponent_tags(self) -> list:
        opponent_tags = []
        async for war in self.ctx.coc.get_league_wars(war_tags=self.war_tags, clan_tag=self.war.clan.tag):
            opponent_tags.append(war.opponent.tag)
        return opponent_tags

    @property
    async def round_number(self) -> int:
        if len(await self._opponent_tags) == 1:
            return 1
        return (await self._opponent_tags).index(self.opponent_tag) + 1

    @property
    def clan_numbers(self):
        clan_numbers = {'winning': emojis.green_numbers, 'losing': emojis.red_numbers, 'tied': emojis.yellow_numbers,
                        'won': emojis.green_numbers, 'lost': emojis.red_numbers, 'tie': emojis.yellow_numbers,
                        'preparation': emojis.orange_numbers}
        return clan_numbers.get(self.war.status, emojis.orange_numbers)

    @property
    def opponent_numbers(self):
        opponent_numbers = {'winning': emojis.red_numbers, 'losing': emojis.green_numbers,
                            'tied': emojis.yellow_numbers, 'won': emojis.red_numbers, 'lost': emojis.green_numbers,
                            'tie': emojis.yellow_numbers}
        return opponent_numbers.get(self.war.status, emojis.orange_numbers)

    @property
    def embed_colour(self):
        colours = {'winning': 0x2ECC71, 'losing': 0xE74C3C, 'tied': 0xF4D03F,
                   'won': 0x2ECC71, 'lost': 0xE74C3C, 'tie': 0xF1C40F}
        return colours.get(self.war.status, 0xE67E22)

    @property
    def versus(self) -> str:
        text = f'{self.clan_numbers[self.war.team_size]} <:vs:860110595788898305> ' \
               f'{self.opponent_numbers[self.war.team_size]}'
        return text

    @property
    def home_players(self) -> str:
        players = ''
        for index, member in enumerate(self.war.clan.members):
            players += f'{index + 1:<3}{member.town_hall:<3}{member.name}\n'
        return players

    @property
    def opponent_players(self) -> str:
        players = ''
        for index, member in enumerate(self.war.opponent.members):
            players += f'{index + 1:<3}{member.town_hall:<3}{member.name}\n'
        return players

    @property
    def clan_composition(self) -> str:
        composition, clan_composition = {}, ''
        for member in sorted(self.war.clan.members, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in composition:
                composition[member.town_hall] = 0
            composition[member.town_hall] += 1
        line_break = 0
        for town_hall, count in composition.items():
            line_break += 1
            clan_composition += f"{emojis.town_hall_emojis[town_hall]} {self.clan_numbers[count]} "
            if line_break == 5:
                line_break = 0
                clan_composition += '\n'
        return clan_composition

    @property
    def opponent_composition(self) -> str:
        composition, opponent_composition = {}, ''
        for member in sorted(self.war.opponent.members, key=lambda player: player.town_hall, reverse=True):
            if member.town_hall not in composition:
                composition[member.town_hall] = 0
            composition[member.town_hall] += 1
        line_break = 0
        for town_hall, count in composition.items():
            line_break += 1
            opponent_composition += f"{emojis.town_hall_emojis[town_hall]} {self.opponent_numbers[count]} "
            if line_break == 5:
                line_break = 0
                opponent_composition += '\n'
        return opponent_composition

    @property
    async def footer_text(self) -> str:
        text = {'winning': 'Winning War', 'won': 'Won War', 'tied': 'War Tied', 'tie': 'War Tied',
                'losing': 'Losing War', 'lost': 'War Lost'}
        return f'{text.get(self.war.status, "")} Round #{await self.round_number}'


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


class UserClanWarLeagueConverter(commands.Converter):
    async def convert(self, ctx, *argument):
        if len(argument) == 0:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to your profile. To link one please check '
                                           f'{ctx.prefix}help profile. To look for an individual clan please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`')
            war = await ClanWarLeagueWar().convert(ctx, fetch['tag'])
            return war

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            war = await ClanWarLeagueWar().convert(ctx, argument[0])
            return war

        if position_regex.match(argument[0]):
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(argument[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument} in your profile. '
                                           f'Run {ctx.prefix}userinfo to check the clans position.')

            war = await ClanWarLeagueWar().convert(ctx, clan_tag)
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

            war = await ClanWarLeagueWar().convert(ctx, clan_tag)
            return war

        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name}            `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} User       `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} ClanTag    `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} DbPosition `\n'
                                   f'**DbPosition must be in between of 1 to 100**')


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


class UserClanWarLeagueGroupConverter(commands.Converter):
    async def convert(self, ctx, *argument):
        if len(argument) == 0:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.author.id)
            if not fetch:
                raise commands.BadArgument(f'No clan is linked to your profile. To link one please check '
                                           f'{ctx.prefix}help profile. To look for an individual clan please run '
                                           f'`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`')
            group = await ClanWarLeagueGroup().convert(ctx, fetch['tag'])
            clan = await ClanConverter().convert(ctx, fetch['tag'])
            return group, clan

        if negative_regex.match(argument[0]):
            raise commands.BadArgument('Please provide the position in positive number.')

        if len(argument) == 1 and zero_regex.match(argument[0]):
            raise commands.BadArgument(f'Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.')

        if tag_validator.match(argument[0].upper()):
            group = await ClanWarLeagueGroup().convert(ctx, argument[0])
            clan = await ClanConverter().convert(ctx, argument[0])
            return group, clan

        if position_regex.match(argument[0]):
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            fetch = await ctx.db.fetch(query, ctx.author.id)
            try:
                clan_tag = [n[0] for n in fetch][int(argument[0]) - 1]
            except IndexError:
                raise commands.BadArgument(f'No clan is linked at position {argument} in your profile. '
                                           f'Run {ctx.prefix}userinfo to check the clans position.')

            group = await ClanWarLeagueGroup().convert(ctx, clan_tag)
            clan = await ClanConverter().convert(ctx, clan_tag)
            return group, clan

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

            group = await ClanWarLeagueGroup().convert(ctx, clan_tag)
            clan = await ClanConverter().convert(ctx, clan_tag)
            return group, clan

        raise commands.BadArgument('Seems like a wrong argument? Please check your argument. Expected:\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name}            `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} User       `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} ClanTag    `\n'
                                   f'• `{ctx.prefix}{ctx.command.qualified_name} DbPosition `\n'
                                   f'**DbPosition must be in between of 1 to 100**')
