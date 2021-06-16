import random
from datetime import datetime

import coc
import discord

from cogs.utils import emojis
from cogs.utils import player_data

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'
colours_list = [0x40E0D0, 0xDE3163, 0xDFFF00, 0x7FFFD4, 0xE4D00A, 0x83ce3b, 0x0f162d, 0xd0ff5d]


async def command_player(player):
    embed = discord.Embed(colour=random.choice(colours_list), timestamp=datetime.utcnow())
    embed.title = f'{player.name} {player.tag}'
    embed.url = player.share_link
    embed.description = f"<:xp:771745710739423242> **{player.exp_level}** {emojis.league[player.league.name]} " \
                        f"**{player.trophies}** <:star:854759881893740555> **{player.war_stars}**"
    if player.clan:
        embed.add_field(name='Player Clan',
                        value=f'[{player.clan.name}]({player.clan.share_link})\n'
                              f'{emojis.position[str(player.role)]}`{str(player.role)}`', inline=False)

    details = f'**Best Trophies**\n{player_data.league_emoji(player.best_trophies)} **{player.best_trophies}**\n' \
              f'**Troops donated**\n{player.donations}<:donated:787717758762745916>\n**Troops received**\n' \
              f'{player.received}<:received:787717758959091763>\n**Attacks Won**\n{player.attack_wins}' \
              f'<:green:770283297422835722>\n**Defences Won**\n{player.defense_wins}<:red:854787358394417182>'
    embed.add_field(name='Basic Stats', value=details, inline=False)
    if player.labels:
        labels = ''
        for label in player.labels:
            labels += f"{emojis.labels[label.name]} **{label.name}**\n"
        embed.add_field(name='Player Labels', value=labels, inline=False)
    embed.set_thumbnail(url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
    return embed


elixir_troops_names = ["Barbarian", "Archer", "Giant", "Goblin", "Wall Breaker", "Balloon", "Wizard",
                       "Healer", "Dragon", "P.E.K.K.A", "Baby Dragon", "Miner", "Electro Dragon", "Yeti",
                       "Dragon Rider"]
dark_troops_names = ["Minion", "Hog Rider", "Valkyrie", "Golem", "Witch", "Lava Hound", "Bowler", "Ice Golem",
                     "Headhunter"]
siege_machines_names = ["Wall Wrecker", "Battle Blimp", "Stone Slammer", "Siege Barracks", "Log Launcher"]
home_hero_names = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]


class PlayerTroops:
    __slots__ = ('elixir', 'dark', 'spell', 'siege', 'hero', 'pet', 'builder_troop', '_builder_hero', 'town_hall',
                 'builder_hall')

    def __init__(self, player: coc.Player) -> None:
        self.town_hall = player.town_hall
        self.builder_hall = player.builder_hall
        self.elixir = [troop for troop in player.home_troops if troop.name in elixir_troops_names]
        self.dark = [troop for troop in player.home_troops if troop.name in dark_troops_names]
        self.spell = [spell for spell in player.spells if player.spells]
        self.siege = [machine for machine in player.troops if machine.name in siege_machines_names]
        self.hero = [hero for hero in player.heroes if hero.name in home_hero_names]
        self.pet = [pet for pet in player.hero_pets if player.hero_pets]
        self.builder_troop = [troop for troop in player.builder_troops if player.builder_hall]
        self._builder_hero = [hero for hero in player.heroes if hero.name not in home_hero_names]

    @staticmethod
    def formatter(level, max_level):
        formatted_message = ''
        if level < 10 <= max_level:
            formatted_message = f'` {level}/{max_level}`'
        if level < 10 > max_level:
            formatted_message = f'` {level}/{max_level} `'
        if level >= 10 <= max_level:
            formatted_message = f'`{level}/{max_level}`'
        return formatted_message

    @staticmethod
    def troops_message(details):
        data, line_break = '', 0
        for emoji, detail in details:
            line_break += 1
            data += f'{emoji} {detail} '
            if line_break == 4:
                line_break = 0
                data += '\n'
        return data

    @property
    def elixir_troops(self) -> str:
        details = []
        if self.elixir:
            for troop in self.elixir:
                level_max = player_data.player_troop_max(self.town_hall).get(troop.name)
                details.append((emojis.elixir_troops_emojis[troop.name], self.formatter(troop.level, level_max)))
        return self.troops_message(details) or None

    @property
    def dark_troops(self) -> str:
        details = []
        if self.dark:
            for troop in self.dark:
                level_max = player_data.dark_troops_max(self.town_hall).get(troop.name)
                details.append((emojis.home_dark_troops[troop.name], self.formatter(troop.level, level_max)))
        return self.troops_message(details) or None

    @property
    def spells(self) -> str:
        details = []
        if self.spell:
            for spell in self.spell:
                max_level = player_data.player_spell_max(self.town_hall).get(spell.name)
                details.append((emojis.spell_emojis[spell.name], self.formatter(spell.level, max_level)))
        return self.troops_message(details) or None

    @property
    def siege_machine(self) -> str:
        details = []
        if self.siege:
            for siege in self.siege:
                details.append((emojis.siege_machines[siege.name], self.formatter(siege.level, siege.max_level)))
        return self.troops_message(details) or None

    @property
    def heroes(self) -> str:
        details = []
        if self.hero:
            for hero in self.hero:
                max_level = player_data.home_hero_max(self.town_hall).get(hero.name)
                details.append((emojis.heroes[hero.name], self.formatter(hero.level, max_level)))
        return self.troops_message(details) or None

    @property
    def pets(self) -> str:
        details = []
        if self.pet:
            for troop in self.pet:
                details.append((emojis.pets[troop.name], self.formatter(troop.level, troop.max_level)))
        return self.troops_message(details) or None

    @property
    def builder_troops(self) -> str:
        details = []
        if self.builder_troop:
            for troop in self.builder_troop:
                level_max = player_data.builder_troop_max(self.builder_hall).get(troop.name)
                details.append((emojis.builder_base_troops[troop.name], self.formatter(troop.level, level_max)))
        return self.troops_message(details) or None

    @property
    def builder_hero(self) -> str:
        detail = []
        if self._builder_hero:
            for hero in self._builder_hero:
                max_level = player_data.builder_hero_max(self.builder_hall)
                detail.append((emojis.heroes[hero.name], self.formatter(hero.level, max_level)))
        return self.troops_message(detail) or None

    @property
    def upgradable_elixir_troops(self) -> str:
        details = []
        if self.elixir:
            for troop in self.elixir:
                max_level = player_data.player_troop_max(self.town_hall).get(troop.name)
                if troop.level == max_level:
                    continue
                details.append((emojis.elixir_troops_emojis[troop.name], self.formatter(troop.level, max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_dark_troops(self) -> str:
        details = []
        if self.dark:
            for troop in self.dark:
                max_level = player_data.dark_troops_max(self.town_hall).get(troop.name)
                if troop.level == max_level:
                    continue
                details.append((emojis.home_dark_troops[troop.name], self.formatter(troop.level, max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_spells(self) -> str:
        details = []
        if self.spell:
            for spell in self.spell:
                max_level = player_data.player_spell_max(self.town_hall).get(spell.name)
                if spell.level == max_level:
                    continue
                details.append((emojis.spell_emojis[spell.name], self.formatter(spell.level, max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_siege_machine(self) -> str:
        details = []
        if self.siege:
            for siege in self.siege:
                if siege.level == siege.max_level:
                    continue
                details.append((emojis.siege_machines[siege.name], self.formatter(siege.level, siege.max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_heroes(self) -> str:
        details = []
        if self.hero:
            for hero in self.hero:
                max_level = player_data.home_hero_max(self.town_hall).get(hero.name)
                if hero.level == max_level:
                    continue
                details.append((emojis.heroes[hero.name], self.formatter(hero.level, max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_pets(self) -> str:
        details = []
        if self.pet:
            for troop in self.pet:
                if troop.level == troop.max_level:
                    continue
                details.append((emojis.pets[troop.name], self.formatter(troop.level, troop.max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_builder_troops(self) -> str:
        details = []
        if self.builder_troop:
            for troop in self.builder_troop:
                max_level = player_data.builder_troop_max(self.builder_hall).get(troop.name)
                if troop.level == max_level:
                    continue
                details.append((emojis.builder_base_troops[troop.name], self.formatter(troop.level, max_level)))
        return self.troops_message(details) or None

    @property
    def upgradable_builder_hero(self) -> str:
        detail = []
        if self._builder_hero:
            for hero in self._builder_hero:
                max_level = player_data.builder_hero_max(self.builder_hall)
                if hero.level == max_level:
                    continue
                detail.append((emojis.heroes[hero.name], self.formatter(hero.level, max_level)))
        return self.troops_message(detail) or None


async def player_troops(player):
    troops = PlayerTroops(player)
    embed = discord.Embed(colour=random.choice(colours_list), timestamp=datetime.utcnow())
    fields = [("Elixir Troops", troops.elixir_troops, False),
              ("Dark Troops", troops.dark_troops, False),
              ("Spells", troops.spells, False),
              ("Siege Machines", troops.siege_machine, False),
              ("Heroes", troops.heroes, False),
              ("Hero Pets", troops.pets, False),
              ("Builder Troops", troops.builder_troops, False),
              ("Battle Machine", troops.builder_hero, False)
              ]
    for name, value, inline in fields:
        if value is None:
            continue
        embed.add_field(name=name, value=value, inline=inline)
    embed.set_author(name=f'Troops of {player.name}', icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
    if player.clan:
        embed.set_footer(text=f"{player.role} of {player.clan.name}", icon_url=url)
    else:
        embed.set_footer(text="Not in a clan!", icon_url=url)
    return embed


async def player_clan_detail(clan):
    clan_compo, clan_compo_send = {}, ""
    players = await clan.get_detailed_members().flatten()
    for player in sorted(players, key=lambda p: p.town_hall, reverse=True):
        if player.town_hall not in clan_compo:
            clan_compo[player.town_hall] = 0
        clan_compo[player.town_hall] += 1

    emoji = ''
    for x, y in clan_compo.items():
        if x in [1, 2, 3, 4, 5, 6, 7, 8]:
            emoji = emojis.peach_numbers
        if x == 9:
            emoji = emojis.black_numbers
        if x == 10:
            emoji = emojis.red_numbers
        if x == 11:
            emoji = emojis.yellow_numbers
        if x == 12:
            emoji = emojis.sky_blue_numbers
        if x == 13:
            emoji = emojis.blue_numbers
        if x == 14:
            emoji = emojis.light_green_emojis
        clan_compo_send += f"{emojis.town_hall_emojis[x]} {emoji[y]}"

    clan_type = ""
    if clan.type == "inviteOnly":
        clan_type = "Invite Only"
    elif clan.type == "open":
        clan_type = "Open"
    elif clan.type == "closed":
        clan_type = "Closed"

    e = discord.Embed(
        description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\nDescription\n{clan.description}\n\n"
                    f"**Leader**\n{clan.get_member_by(role=coc.Role.leader)}\n"
                    f"**Clan Type**\n{emojis.clan_type_emojis[clan.type]} {clan_type}\n"
                    f"**Location**\n{clan.location}\n"
                    f"**Clan Trophies**\n<:hbt:783285740049006682> {clan.points}\n"
                    f"**Clan Versus Trophies**\n<:builder_base_troops:783285680750723092> {clan.versus_points}\n"
                    f"**Composition**\n{clan_compo_send}",
        colour=random.choice(colours_list),
        timestamp=datetime.utcnow())
    e.set_thumbnail(url=clan.badge.url)
    e.set_footer(text=f"Total Members - {clan.member_count}/50", icon_url=url)
    return e


# noinspection SpellCheckingInspection
async def player_troops_checker(player):
    troops = PlayerTroops(player)
    embed = discord.Embed(colour=random.choice(colours_list), timestamp=datetime.utcnow())
    fields = [("Elixir Troops", troops.upgradable_elixir_troops, False),
              ("Dark Troops", troops.upgradable_dark_troops, False),
              ("Spells", troops.upgradable_spells, False),
              ("Siege Machines", troops.upgradable_siege_machine, False),
              ("Heroes", troops.upgradable_heroes, False),
              ("Hero Pets", troops.upgradable_pets, False),
              ("Builder Troops", troops.upgradable_builder_troops, False),
              ("Battle Machine", troops.upgradable_builder_hero, False)
              ]
    for name, value, inline in fields:
        if value is None:
            continue
        embed.add_field(name=name, value=value, inline=inline)
    embed.set_author(name=f'Upgradeable troops for {player.name}',
                     icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
    if player.clan:
        embed.set_footer(text=f"{player.role} of {player.clan.name}", icon_url=url)
    else:
        embed.set_footer(text="Not in a clan!", icon_url=url)
    return embed
