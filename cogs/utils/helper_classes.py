import datetime

import discord

from cogs.utils import emojis


class EmbedHelper:
    def __init__(self, bot):
        self.bot = bot
        self.timestamp = datetime.datetime.utcnow()

    @staticmethod
    def error_embed(description) -> discord.Embed:
        return discord.Embed(title="Error", description=description, color=0xFF3333)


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
        clan_numbers = {
            "winning": emojis.green_numbers,
            "losing": emojis.red_numbers,
            "tied": emojis.yellow_numbers,
            "won": emojis.green_numbers,
            "lost": emojis.red_numbers,
            "tie": emojis.yellow_numbers,
            "preparation": emojis.orange_numbers,
        }
        return clan_numbers.get(self.war.status, emojis.orange_numbers)

    @property
    def opponent_numbers(self):
        opponent_numbers = {
            "winning": emojis.red_numbers,
            "losing": emojis.green_numbers,
            "tied": emojis.yellow_numbers,
            "won": emojis.red_numbers,
            "lost": emojis.green_numbers,
            "tie": emojis.yellow_numbers,
        }
        return opponent_numbers.get(self.war.status, emojis.orange_numbers)

    @property
    def embed_colour(self):
        colours = {
            "winning": 0x2ECC71,
            "losing": 0xE74C3C,
            "tied": 0xF4D03F,
            "won": 0x2ECC71,
            "lost": 0xE74C3C,
            "tie": 0xF1C40F,
        }
        return colours.get(self.war.status, 0xE67E22)

    @property
    def versus(self) -> str:
        return (
            f"{self.clan_numbers[self.war.team_size]} <:vs:860110595788898305> "
            f"{self.opponent_numbers[self.war.team_size]}"
        )

    @property
    def home_players(self) -> str:
        return "".join(
            f"{index + 1:<3}{member.town_hall:<3}{member.name}\n" for index, member in enumerate(self.war.clan.members)
        )

    @property
    def opponent_players(self) -> str:
        return "".join(
            f"{index + 1:<3}{member.town_hall:<3}{member.name}\n"
            for index, member in enumerate(self.war.opponent.members)
        )

    @property
    def clan_composition(self) -> str:
        composition, clan_composition = {}, ""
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
                clan_composition += "\n"
        return clan_composition

    @property
    def opponent_composition(self) -> str:
        composition, opponent_composition = {}, ""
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
                opponent_composition += "\n"
        return opponent_composition

    @property
    async def footer_text(self) -> str:
        text = {
            "winning": "Winning War",
            "won": "Won War",
            "tied": "War Tied",
            "tie": "War Tied",
            "losing": "Losing War",
            "lost": "War Lost",
        }
        return f'{text.get(self.war.status, "")} Round #{await self.round_number}'
