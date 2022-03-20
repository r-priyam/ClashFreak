from __future__ import annotations

import random
from typing import Optional

import discord
from discord.ext import commands

from cogs.utils import emojis

VERIFICATION_MESSAGE = """**Clan Verification**
Please set {label_emoji} **{label}** in your clan labels to verify that you are the Leader/Co-Leader of the clan and to verify the clan for this server.

If you don't have space to add any new clan label then please remove any from the current one to add and then you can revert your labels after the verification is completed.

After changing the label please at least wait for 2 minutes before running any start command again.

**Note:**
**1.** You can change the clan labels after verification.
**2.** This is a **One time process** to keep the bot safe from being abused.
**3.** You can also complete the verification process by linking an account to bot which is a **Leader/Co-Leader** in {clan}. Please run `{prefix}help add base` to get help on how to link the account.
After linking an account just run any start command again and it will verify automatically.
"""  # noqa: E501


class EmbedHelper:
    def __init__(self, bot):
        self.bot = bot
        self.timestamp = discord.utils.utcnow()

    @staticmethod
    def error_embed(description) -> discord.Embed:
        return discord.Embed(title="Error", description=description, color=0xFF3333)


class ClanWarLeagueHelper:
    def __init__(self, ctx, war, war_tags=None) -> None:
        self.ctx = ctx
        self.war = war
        self._war_tags = war_tags

    @classmethod
    def cwl_data(cls, ctx, war, war_tags: Optional[list] = None):
        return cls(ctx, war, war_tags) if war_tags else cls(ctx, war)

    @property
    def opponent_tag(self) -> str:
        if self.war.opponent:
            return self.war.opponent.tag
        raise commands.BadArgument("Something is wrong on the API side. Please try after sometime!")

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
            if war.opponent:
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


CLAN_LABELS = [
    "Clan Wars",
    "Clan War League",
    "Trophy Pushing",
    "Friendly Wars",
    "Clan Games",
    "Builder Base",
    "Base Designing",
    "International",
    "Farming",
    "Donations",
    "Friendly",
    "Talkative",
    "Underdog",
    "Relaxed",
    "Competitive",
    "Newbie Friendly",
]


class Verification:
    def __init__(self, interaction: discord.Interaction, clan, fetch_clan) -> None:
        self.interaction = interaction
        self.guild_id = fetch_clan.get("guild_id")
        self.label = fetch_clan.get("label")
        self.state = fetch_clan.get("state")
        self.clan_tag = fetch_clan.get("clan_tag")
        self.clan = clan
        self.clan_labels = [label.name for label in clan.labels if clan.labels]

    async def verify_guild(self) -> bool:
        if not self.guild_id:
            return False
        if self.interaction.guild_id == self.guild_id and self.state:
            return True
        if self.interaction.guild_id == self.guild_id and self.label in self.clan_labels:
            await self.verification_inserter(
                self.interaction.guild.name, self.interaction.guild_id, self.clan.name, self.clan.tag, True, None, report=True  # type: ignore
            )
            return True
        return False

    async def verify_player(self) -> bool:
        query = """SELECT tag FROM players WHERE user_id = $1"""
        fetch = await self.interaction.client.db.fetch(query, self.interaction.user.id)  # type: ignore
        if not fetch:
            return False

        async for player in self.interaction.client.coc.get_players((n[0] for n in fetch)):  # type: ignore
            return bool(
                player.clan and str(player.role) in {"Leader", "Co-Leader"} and player.clan.tag == self.clan.tag
            )

        return False

    async def label_generator(self) -> str:
        if self.label and self.interaction.guild_id == self.guild_id:
            return self.label
        remaining = [x for x in CLAN_LABELS + self.clan_labels if x not in CLAN_LABELS or x not in self.clan_labels]
        self.label = random.choice(remaining)
        await self.verification_inserter(
            self.interaction.guild.name,  # type: ignore
            self.interaction.guild_id,
            self.clan.name,
            self.clan.tag,
            False,
            self.label,
            report=False,
        )
        self.interaction.client.dispatch(
            "verification_request", self.interaction, self.clan, self.clan_labels, self.label
        )
        return self.label

    async def verification_send(self):
        await self.label_generator()
        e = discord.Embed()
        e.title = self.clan.name
        e.url = self.clan.share_link
        e.set_thumbnail(url=self.clan.badge.small)
        e.description = VERIFICATION_MESSAGE.format(
            label_emoji=emojis.labels[self.label], label=self.label, clan=self.clan, prefix='@Clash Freak'
        )  # noqa
        await self.interaction.edit_original_message(embed=e)

    async def verification_inserter(self, *args, **kwargs):
        query = """INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state, label)
                   VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_name =
                   excluded.guild_name, guild_id = excluded.guild_id, clan_name = excluded.clan_name, state =
                   excluded.state, label = excluded.label
                """
        await self.interaction.client.db.execute(query, *args)  # type: ignore
        if kwargs.pop("report"):
            self.interaction.client.dispatch(
                "verification_completion", self.interaction, self.clan, self.clan_labels, self.label
            )

    async def verification_check(self) -> bool:
        if self.interaction.user.id in (554882868091027456, 753235286066200596):
            return True
        if await self.verify_guild():
            return True
        if not await self.verify_guild() and await self.verify_player():
            return True
        await self.verification_send()
        return False

    @classmethod
    async def verify(cls, interaction: discord.Interaction, clan):
        query = """SELECT guild_id, label, state FROM clan_ver_conf WHERE clan_tag = $1"""
        fetch = await interaction.client.db.fetchrow(query, clan.tag)  # type: ignore
        if clan.member_count == 0:
            raise commands.BadArgument("Clan has 0 members. Please check your tag!")
        return cls(interaction, clan, dict(fetch) if fetch else {})
