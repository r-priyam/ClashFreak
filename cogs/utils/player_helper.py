from datetime import datetime
from time import time

import coc
import discord

from cogs.utils import colours
from cogs.utils import emojis

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'


def league_emoji(trophies):
    if trophies in range(0, 399):
        return "<:ur:773483055226683393>"
    if trophies in range(400, 499):
        return "<:b1:773482733561184277>"
    if trophies in range(500, 599):
        return "<:b2:773482733615316993>"
    if trophies in range(600, 799):
        return "<:b3:773482734043004928>"
    if trophies in range(800, 999):
        return "<:s1:773482733375586354>"
    if trophies in range(1000, 1199):
        return "<:s2:773482733002293279>"
    if trophies in range(1200, 1399):
        return "<:s3:773482733330366494>"
    if trophies in range(1400, 1599):
        return "<:g1:773482079735382037>"
    if trophies in range(1600, 1799):
        return "<:g2:773482103778181130>"
    if trophies in range(1800, 1999):
        return "<:g3:773482136816451604>"
    if trophies in range(2000, 2199):
        return "<:c1:773481925674795008>"
    if trophies in range(2200, 2399):
        return "<:c2:773481953285898250>"
    if trophies in range(2400, 2599):
        return "<:c3:773482021325635594>"
    if trophies in range(2600, 2799):
        return "<:m1:773480912175628318>"
    if trophies in range(2800, 2999):
        return "<:m2:773480967046168606>"
    if trophies in range(3000, 3199):
        return "<:m3:773481006484684811>"
    if trophies in range(3200, 3499):
        return "<:c1:773480666112589824>"
    if trophies in range(3500, 3799):
        return "<:c2:773480757116272640>"
    if trophies in range(3800, 4099):
        return "<:c3:773480843611471902>"
    if trophies in range(4100, 4399):
        return "<:t1:773480537658490891>"
    if trophies in range(4400, 4699):
        return "<:t2:773480566716235807>"
    if trophies in range(4700, 4999):
        return "<:t3:773480601298141205>"
    else:
        return "<:le:773480348981788673>"


def player_troop_max(town_hall):
    if town_hall == 14:
        levels = {
            "Barbarian": 10,
            "Archer": 10,
            "Giant": 10,
            "Goblin": 8,
            "Wall Breaker": 10,
            "Balloon": 10,
            "Wizard": 10,
            "Healer": 7,
            "Dragon": 9,
            "P.E.K.K.A": 9,
            "Baby Dragon": 8,
            "Miner": 7,
            "Electro Dragon": 5,
            "Yeti": 3,
            "Dragon Rider": 3}
        return levels
    if town_hall == 13:
        levels = {
            "Barbarian": 9,
            "Archer": 9,
            "Giant": 10,
            "Goblin": 8,
            "Wall Breaker": 9,
            "Balloon": 9,
            "Wizard": 10,
            "Healer": 6,
            "Dragon": 8,
            "P.E.K.K.A": 9,
            "Baby Dragon": 7,
            "Miner": 7,
            "Electro Dragon": 4,
            "Yeti": 3}
        return levels
    if town_hall == 12:
        levels = {
            "Barbarian": 8,
            "Archer": 8,
            "Giant": 9,
            "Goblin": 7,
            "Wall Breaker": 8,
            "Balloon": 8,
            "Wizard": 9,
            "Healer": 5,
            "Dragon": 7,
            "P.E.K.K.A": 8,
            "Baby Dragon": 6,
            "Miner": 6,
            "Electro Dragon": 3,
            "Yeti": 2
        }
        return levels
    if town_hall == 11:
        levels = {
            "Barbarian": 8,
            "Archer": 8,
            "Giant": 8,
            "Goblin": 7,
            "Wall Breaker": 7,
            "Balloon": 7,
            "Wizard": 8,
            "Healer": 5,
            "Dragon": 6,
            "P.E.K.K.A": 7,
            "Baby Dragon": 5,
            "Miner": 5,
            "Electro Dragon": 2
        }
        return levels
    if town_hall == 10:
        levels = {
            "Barbarian": 7,
            "Archer": 7,
            "Giant": 7,
            "Goblin": 7,
            "Wall Breaker": 6,
            "Balloon": 6,
            "Wizard": 7,
            "Healer": 4,
            "Dragon": 5,
            "P.E.K.K.A": 6,
            "Baby Dragon": 4,
            "Miner": 3
        }
        return levels
    if town_hall == 9:
        levels = {
            "Barbarian": 6,
            "Archer": 6,
            "Giant": 6,
            "Goblin": 6,
            "Wall Breaker": 5,
            "Balloon": 6,
            "Wizard": 6,
            "Healer": 4,
            "Dragon": 4,
            "P.E.K.K.A": 4,
            "Baby Dragon": 2
        }
        return levels
    if town_hall == 8:
        levels = {
            "Barbarian": 5,
            "Archer": 5,
            "Giant": 5,
            "Goblin": 5,
            "Wall Breaker": 5,
            "Balloon": 5,
            "Wizard": 5,
            "Healer": 3,
            "Dragon": 3,
            "P.E.K.K.A": 3
        }
        return levels
    if town_hall == 7:
        levels = {
            "Barbarian": 4,
            "Archer": 4,
            "Giant": 4,
            "Goblin": 4,
            "Wall Breaker": 4,
            "Balloon": 4,
            "Wizard": 4,
            "Healer": 2,
            "Dragon": 2
        }
        return levels
    if town_hall == 6:
        levels = {
            "Barbarian": 3,
            "Archer": 3,
            "Giant": 3,
            "Goblin": 3,
            "Wall Breaker": 3,
            "Balloon": 3,
            "Wizard": 3,
            "Healer": 1
        }
        return levels
    if town_hall == 5:
        levels = {
            "Barbarian": 3,
            "Archer": 3,
            "Giant": 2,
            "Goblin": 3,
            "Wall Breaker": 2,
            "Balloon": 2,
            "Wizard": 2
        }
        return levels
    if town_hall == 4:
        levels = {
            "Barbarian": 2,
            "Archer": 2,
            "Giant": 2,
            "Goblin": 2,
            "Wall Breaker": 2,
            "Balloon": 2
        }
        return levels
    if town_hall == 3:
        levels = {
            "Barbarian": 2,
            "Archer": 2,
            "Giant": 1,
            "Goblin": 2,
            "Wall Breaker": 1
        }
        return levels
    if town_hall == 2:
        levels = {
            "Barbarian": 1,
            "Archer": 1,
            "Giant": 1
        }
        return levels


def player_spell_max(town_hall):
    if town_hall == 14:
        levels = {'Lightning Spell': 9,
                  'Healing Spell': 8,
                  'Rage Spell': 6,
                  'Jump Spell': 4,
                  'Freeze Spell': 7,
                  'Clone Spell': 7,
                  'Invisibility Spell': 4,
                  'Poison Spell': 8,
                  'Earthquake Spell': 5,
                  'Haste Spell': 5,
                  'Skeleton Spell': 7,
                  'Bat Spell': 5
                  }
        return levels
    if town_hall == 13:
        levels = {'Lightning Spell': 9,
                  'Healing Spell': 8,
                  'Rage Spell': 6,
                  'Jump Spell': 4,
                  'Freeze Spell': 7,
                  'Clone Spell': 6,
                  'Invisibility Spell': 4,
                  'Poison Spell': 7,
                  'Earthquake Spell': 5,
                  'Haste Spell': 5,
                  'Skeleton Spell': 7,
                  'Bat Spell': 5
                  }
        return levels
    if town_hall == 12:
        levels = {'Lightning Spell': 9,
                  'Healing Spell': 7,
                  'Rage Spell': 6,
                  'Jump Spell': 3,
                  'Freeze Spell': 7,
                  'Clone Spell': 5,
                  'Invisibility Spell': 3,
                  'Poison Spell': 6,
                  'Earthquake Spell': 5,
                  'Haste Spell': 5,
                  'Skeleton Spell': 6,
                  'Bat Spell': 5
                  }
        return levels
    if town_hall == 11:
        levels = {'Lightning Spell': 8,
                  'Healing Spell': 7,
                  'Rage Spell': 5,
                  'Jump Spell': 3,
                  'Freeze Spell': 6,
                  'Clone Spell': 5,
                  'Invisibility Spell': 2,
                  'Poison Spell': 5,
                  'Earthquake Spell': 5,
                  'Haste Spell': 5,
                  'Skeleton Spell': 4,
                  'Bat Spell': 4
                  }
        return levels
    if town_hall == 10:
        levels = {'Lightning Spell': 7,
                  'Healing Spell': 7,
                  'Rage Spell': 5,
                  'Jump Spell': 3,
                  'Freeze Spell': 5,
                  'Clone Spell': 3,
                  'Poison Spell': 4,
                  'Earthquake Spell': 4,
                  'Haste Spell': 4,
                  'Skeleton Spell': 3,
                  'Bat Spell': 2
                  }
        return levels
    if town_hall == 9:
        levels = {'Lightning Spell': 6,
                  'Healing Spell': 6,
                  'Rage Spell': 5,
                  'Jump Spell': 2,
                  'Freeze Spell': 1,
                  'Poison Spell': 3,
                  'Earthquake Spell': 3,
                  'Haste Spell': 2,
                  'Skeleton Spell': 1
                  }
        return levels
    if town_hall == 8:
        levels = {'Lightning Spell': 5,
                  'Healing Spell': 5,
                  'Rage Spell': 5,
                  'Poison Spell': 2,
                  'Earthquake Spell': 2
                  }
        return levels
    if town_hall == 7:
        levels = {'Lightning Spell': 4,
                  'Healing Spell': 4,
                  'Rage Spell': 4
                  }
        return levels
    if town_hall == 6:
        levels = {'Lightning Spell': 4,
                  'Healing Spell': 3
                  }
        return levels
    if town_hall in [4, 5]:
        levels = {'Lightning Spell': 4
                  }
        return levels


def home_hero_max(town_hall):
    if town_hall == 14:
        levels = {"Barbarian King": 80,
                  "Archer Queen": 80,
                  "Grand Warden": 55,
                  "Royal Champion": 30
                  }
        return levels
    if town_hall == 13:
        levels = {"Barbarian King": 75,
                  "Archer Queen": 75,
                  "Grand Warden": 50,
                  "Royal Champion": 25
                  }
        return levels
    if town_hall == 12:
        levels = {"Barbarian King": 65,
                  "Archer Queen": 65,
                  "Grand Warden": 40
                  }
        return levels
    if town_hall == 11:
        levels = {"Barbarian King": 50,
                  "Archer Queen": 50,
                  "Grand Warden": 20
                  }
        return levels
    if town_hall == 10:
        levels = {"Barbarian King": 40,
                  "Archer Queen": 40
                  }
        return levels
    if town_hall == 9:
        levels = {"Barbarian King": 30,
                  "Archer Queen": 30
                  }
        return levels
    if town_hall == 8:
        levels = {"Barbarian King": 10
                  }
        return levels
    if town_hall == 7:
        levels = {"Barbarian King": 5
                  }
        return levels
    else:
        pass


def builder_hero_max(builder_hall):
    if builder_hall == 9:
        return 30
    if builder_hall == 8:
        return 25
    if builder_hall == 7:
        return 20
    if builder_hall == 6:
        return 10
    if builder_hall == 5:
        return 5


def dark_troops_max(town_hall):
    if town_hall == 14:
        levels = {"Minion": 10,
                  "Hog Rider": 10,
                  "Valkyrie": 9,
                  "Golem": 10,
                  "Witch": 5,
                  "Lava Hound": 6,
                  "Bowler": 5,
                  "Ice Golem": 6,
                  "Headhunter": 3
                  }
        return levels
    if town_hall == 13:
        levels = {"Minion": 9,
                  "Hog Rider": 10,
                  "Valkyrie": 8,
                  "Golem": 10,
                  "Witch": 5,
                  "Lava Hound": 6,
                  "Bowler": 5,
                  "Ice Golem": 5,
                  "Headhunter": 3
                  }
        return levels
    if town_hall == 12:
        levels = {"Minion": 8,
                  "Hog Rider": 9,
                  "Valkyrie": 7,
                  "Golem": 9,
                  "Witch": 5,
                  "Lava Hound": 5,
                  "Bowler": 4,
                  "Ice Golem": 5,
                  "Headhunter": 2
                  }
        return levels
    if town_hall == 11:
        levels = {"Minion": 7,
                  "Hog Rider": 7,
                  "Valkyrie": 6,
                  "Golem": 7,
                  "Witch": 4,
                  "Lava Hound": 4,
                  "Bowler": 3,
                  "Ice Golem": 3
                  }
        return levels
    if town_hall == 10:
        levels = {"Minion": 6,
                  "Hog Rider": 6,
                  "Valkyrie": 5,
                  "Golem": 5,
                  "Witch": 3,
                  "Lava Hound": 3,
                  "Bowler": 2
                  }
        return levels
    if town_hall == 9:
        levels = {"Minion": 5,
                  "Hog Rider": 5,
                  "Valkyrie": 4,
                  "Golem": 4,
                  "Witch": 2,
                  "Lava Hound": 2
                  }
        return levels
    if town_hall == 8:
        levels = {"Minion": 4,
                  "Hog Rider": 4,
                  "Valkyrie": 2,
                  "Golem": 2
                  }
        return levels
    if town_hall == 7:
        levels = {"Minion": 2,
                  "Hog Rider": 2
                  }
        return levels
    else:
        return None


def builder_troop_max(builder_hall):
    if builder_hall == 9:
        levels = {'Raged Barbarian': 18,
                  'Sneaky Archer': 18,
                  'Boxer Giant': 18,
                  'Beta Minion': 18,
                  'Bomber': 18,
                  'Baby Dragon': 18,
                  'Cannon Cart': 18,
                  'Night Witch': 18,
                  'Drop Ship': 18,
                  'Super P.E.K.K.A': 18,
                  'Hog Glider': 18
                  }
        return levels
    if builder_hall == 8:
        levels = {'Raged Barbarian': 16,
                  'Sneaky Archer': 16,
                  'Boxer Giant': 16,
                  'Beta Minion': 16,
                  'Bomber': 16,
                  'Baby Dragon': 16,
                  'Cannon Cart': 16,
                  'Night Witch': 16,
                  'Drop Ship': 16,
                  'Super P.E.K.K.A': 16,
                  'Hog Glider': 2}
        return levels
    if builder_hall == 7:
        levels = {'Raged Barbarian': 14,
                  'Sneaky Archer': 14,
                  'Boxer Giant': 14,
                  'Beta Minion': 14,
                  'Bomber': 14,
                  'Baby Dragon': 14,
                  'Cannon Cart': 14,
                  'Night Witch': 14,
                  'Drop Ship': 14,
                  'Super P.E.K.K.A': 2}
        return levels
    if builder_hall == 6:
        levels = {'Raged Barbarian': 12,
                  'Sneaky Archer': 12,
                  'Boxer Giant': 12,
                  'Beta Minion': 12,
                  'Bomber': 12,
                  'Baby Dragon': 12,
                  'Cannon Cart': 12,
                  'Night Witch': 12,
                  'Drop Ship': 2}
        return levels
    if builder_hall == 5:
        levels = {'Raged Barbarian': 10,
                  'Sneaky Archer': 10,
                  'Boxer Giant': 10,
                  'Beta Minion': 10,
                  'Bomber': 10,
                  'Baby Dragon': 10,
                  'Cannon Cart': 10,
                  'Night Witch': 2}
        return levels
    if builder_hall == 4:
        levels = {'Raged Barbarian': 8,
                  'Sneaky Archer': 8,
                  'Boxer Giant': 8,
                  'Beta Minion': 8,
                  'Bomber': 8,
                  'Baby Dragon': 8,
                  'Cannon Cart': 2}
        return levels
    if builder_hall == 3:
        levels = {'Raged Barbarian': 6,
                  'Sneaky Archer': 6,
                  'Boxer Giant': 4,
                  'Beta Minion': 4,
                  'Bomber': 2,
                  'Baby Dragon': 2}
        return levels
    if builder_hall == 2:
        levels = {'Raged Barbarian': 4,
                  'Sneaky Archer': 4,
                  'Boxer Giant': 2,
                  'Beta Minion': 2
                  }
        return levels
    if builder_hall == 1:
        levels = {'Raged Barbarian': 2,
                  'Sneaky Archer': 2}
        return levels
    else:
        return None


async def command_player(player):
    start = time()
    league_e = league_emoji(player.best_trophies)
    colour = await colours.player_embed_colour(player.town_hall)
    if player.clan is None:
        player_clan = "***None***"
    else:
        player_clan = f"[{player.clan}]({player.clan.share_link})"

    player_labels = ""
    if player.labels:
        a = [label.name for label in player.labels]
        for b in a:
            player_labels += f"{emojis.labels[b]} `{b}`\n"
    else:
        player_labels = None

    end = time()
    if player.clan:
        embed = discord.Embed(description=f"**[{player.name} - {player.tag}]({player.share_link})**\n"
                                          f"<:xp:771745710739423242>**`{player.exp_level}`**  {emojis.league[player.league.name]}**`{player.trophies}`** :star:**`{player.war_stars}`**\n"
                                          f"\n**Clan**\n**{player_clan}**\n**Position**\n{emojis.position[str(player.role)]}`{str(player.role)}`\n**Best Trophies**\n{league_e} `{player.best_trophies}`\n"
                                          f"**Received/Donated**\n`[{player.received}/{player.donations}]`\n"
                                          f"**Attack Wins / Defense Wins**\n`[{player.attack_wins} / {player.defense_wins}]`\n"
                                          f"**Labels**\n{player_labels}",
                              colour=colour, timestamp=datetime.utcnow())
        embed.set_thumbnail(url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        embed.set_footer(text=f"Response time: {(end - start) * 1000:.2f} ms", icon_url=url)
        return embed
    else:
        embed = discord.Embed(description=f"**[{player.name} - {player.tag}]({player.share_link})**\n"
                                          f"<:xp:771745710739423242>**`{player.exp_level}`**  {emojis.league[player.league.name]}**`{player.trophies}`** :star:**`{player.war_stars}`**\n"
                                          f"**Best Trophies**\n{league_e} `{player.best_trophies}`\n"
                                          f"**Received/Donated**\n`[{player.received}/{player.donations}]`\n"
                                          f"**Attack Wins / Defense Wins**\n`[{player.attack_wins}/{player.defense_wins}]`\n"
                                          f"**Labels**\n{player_labels}",
                              colour=colour, timestamp=datetime.utcnow())
        embed.set_thumbnail(url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        embed.set_footer(text=f"Response time: {(end - start) * 1000:.2f} ms", icon_url=url)
        return embed


async def player_troops(player):
    elixir_troops = ["Barbarian", "Archer", "Giant", "Goblin", "Wall Breaker", "Balloon", "Wizard",
                     "Healer", "Dragon", "P.E.K.K.A", "Baby Dragon", "Miner", "Electro Dragon", "Yeti", "Dragon Rider"]
    dark_troops = ["Minion", "Hog Rider", "Valkyrie", "Golem", "Witch", "Lava Hound", "Bowler",
                   "Ice Golem", "Headhunter"]
    sm_troops = ["Wall Wrecker", "Battle Blimp", "Stone Slammer", "Siege Barracks", "Log Launcher"]
    builder_hero = ["Battle Machine"]
    home_hero = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]

    elixir_troops_levels = ""
    dark_troops_levels = ""
    spell_levels = ""
    home_heroes_levels = ""
    builder_troops_levels = ""
    builder_hero_level = ""
    siege_machine_levels = ""
    player_pets = ""

    elixir = [troop for troop in player.home_troops if troop.name in elixir_troops]

    level = ""
    line_break = 0
    if elixir:
        for x in elixir:
            line_break += 1
            emoji = emojis.elixir_troops_emojis[x.name]
            levels_max = player_troop_max(player.town_hall)
            levels_m = levels_max[x.name]

            if x.level < 10 <= levels_m:
                level = f'` {x.level}/{levels_m}`'
            if x.level < 10 > levels_m:
                level = f'` {x.level}/{levels_m} `'
            if x.level >= 10 <= levels_m:
                level = f'`{x.level}/{levels_m}`'

            elixir_troops_levels += f'{emoji} {level} '
            if line_break == 4:
                line_break = 0
                elixir_troops_levels += "\n"
    else:
        elixir_troops_levels = None

    line_break = 0
    dark = [troop for troop in player.home_troops if troop.name in dark_troops]
    if dark:
        for x in dark:
            line_break += 1
            emoji = emojis.home_dark_troops[x.name]
            levels_max = dark_troops_max(player.town_hall)
            levels_m = levels_max[x.name]

            if x.level < 10 <= levels_m:
                level = f'` {x.level}/{levels_m}`'
            if x.level < 10 > levels_m:
                level = f'` {x.level}/{levels_m} `'
            if x.level >= 10 <= levels_m:
                level = f'`{x.level}/{levels_m}`'

            dark_troops_levels += f'{emoji} {level} '
            if line_break == 4:
                line_break = 0
                dark_troops_levels += "\n"
    else:
        dark_troops_levels = None

    line_break = 0
    max_level = player_spell_max(player.town_hall)
    if player.spells:
        for spell in player.spells:
            line_break += 1
            level = f'` {spell.level}/{max_level[spell.name]} `'
            spell_levels += f"{emojis.spell_emojis[spell.name]} {level} "
            if line_break == 4:
                line_break = 0
                spell_levels += "\n"
    else:
        spell_levels = None

    if player.heroes:
        max_level = home_hero_max(player.town_hall)
        for hero in player.heroes:
            if hero.name in home_hero:
                level_m = max_level[hero.name]
                emoji = emojis.heroes[hero.name]

                if hero.level < 10:
                    level = f'` {hero.level}/{level_m}`'
                else:
                    level = f'`{hero.level}/{level_m}`'
                home_heroes_levels += f"{emoji} {level} "
    else:
        home_heroes_levels = None

    if player.hero_pets:
        for pet in player.hero_pets:
            if pet.level < 10:
                level = f'` {pet.level}/{pet.max_level}`'
            else:
                level = f'`{pet.level}/{pet.max_level}`'
            player_pets += f"{emojis.pets[pet.name]} {level} "
    else:
        player_pets = None

    her = [h for h in player.heroes if player.heroes and h in builder_hero]
    if her:
        for hero in player.heroes:
            if hero.name in builder_hero:
                emoji = emojis.heroes[hero.name]
                max_level = builder_hero_max(player.builder_hall)
                builder_hero_level += f"{emoji} `{hero.level}/{max_level}` "
    else:
        builder_hero_level = None

    d = 0
    if player.builder_hall:
        if player.builder_troops:
            for x in player.builder_troops:
                d += 1
                emoji = emojis.builder_base_troops[x.name]
                max_troop = builder_troop_max(player.builder_hall)
                levels_m = max_troop[x.name]

                if x.level < 10 <= levels_m:
                    level = f'` {x.level}/{levels_m}`'
                if x.level < 10 > levels_m:
                    level = f'` {x.level}/{levels_m} `'
                if x.level >= 10 <= levels_m:
                    level = f'`{x.level}/{levels_m}`'

                builder_troops_levels += f'{emoji} {level} '
                if d == 4:
                    d = 0
                    builder_troops_levels += "\n"
    else:
        builder_troops_levels = None

    e = 0
    sieges = [troop for troop in player.troops if troop.name in sm_troops]
    if sieges:
        for x in sieges:
            e += 1
            emoji = emojis.siege_machines[x.name]
            level = f'` {x.level}/{x.max_level} `'
            siege_machine_levels += f"{emoji} {level} "
            if e == 4:
                e = 0
                siege_machine_levels += "\n"
    else:
        siege_machine_levels = None

    e = discord.Embed()
    fields = [("Elixir Troops", elixir_troops_levels, False),
              ("Dark Troops", dark_troops_levels, False),
              ("Spells", spell_levels, False),
              ("Siege Machines", siege_machine_levels, False),
              ("Heroes", home_heroes_levels, False),
              ("Hero Pets", player_pets, False),
              ("Builder Troops", builder_troops_levels, False),
              ("Battle Machine", builder_hero_level, False)
              ]
    for name, value, inline in fields:
        if value is None:
            continue
        e.add_field(name=name, value=value, inline=inline)
    e.set_author(name=f'Troops of {player.name}',
                 icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
    if player.clan:
        e.set_footer(text=f"{player.role} of {player.clan.name}", icon_url=url)
    else:
        e.set_footer(text="Not in a clan!", icon_url=url)
    return e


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

    colour = await colours.clan_embed_colour(clan.level)

    e = discord.Embed(
        description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\nDescription\n{clan.description}\n\n"
                    f"**Leader**\n{clan.get_member_by(role=coc.Role.leader)}\n"
                    f"**Clan Type**\n{emojis.clan_type_emojis[clan.type]} {clan_type}\n"
                    f"**Location**\n{clan.location}\n"
                    f"**Clan Trophies**\n<:hbt:783285740049006682> {clan.points}\n"
                    f"**Clan Versus Trophies**\n<:builder_base_troops:783285680750723092> {clan.versus_points}\n"
                    f"**Composition**\n{clan_compo_send}",
        colour=colour,
        timestamp=datetime.utcnow())
    e.set_thumbnail(url=clan.badge.url)
    e.set_footer(text=f"Total Members - {clan.member_count}/50", icon_url=url)
    return e


# noinspection SpellCheckingInspection
async def player_troops_checker(player):
    elixir_troops = ["Barbarian", "Archer", "Giant", "Goblin", "Wall Breaker", "Balloon", "Wizard",
                     "Healer", "Dragon", "P.E.K.K.A", "Baby Dragon", "Miner", "Electro Dragon", "Yeti"]
    dark_troops = ["Minion", "Hog Rider", "Valkyrie", "Golem", "Witch", "Lava Hound", "Bowler",
                   "Ice Golem", "Headhunter"]
    siege_machines = ["Wall Wrecker", "Battle Blimp", "Stone Slammer", "Siege Barracks", "Log Launcher"]
    builder_hero = ["Battle Machine"]
    home_heroes = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]

    elixir_troops_levels = ""
    dark_troops_levels = ""
    spell_levels = ""
    home_heroes_levels = ""
    builder_troops_levels = ""
    builder_hero_level = ""
    siege_machine_levels = ""
    player_pets = ""

    elixir = [troop for troop in player.home_troops if troop.name in elixir_troops]
    a = 0
    if elixir:
        for x in elixir:
            emoji = emojis.elixir_troops_emojis[x.name]
            levels_max = player_troop_max(player.town_hall)
            levels_m = levels_max[x.name]
            if x.level == levels_m:
                pass
            else:
                a += 1
                if x.level > 9:
                    level = f'`{x.level}/{levels_m}`'
                else:
                    level = f'` {x.level}/{levels_m} `'
                elixir_troops_levels += f'{str(emoji)} {level}'
                if a == 4:
                    a = 0
                    elixir_troops_levels += "\n"
        if len(elixir_troops_levels) == 0:
            elixir_troops_levels = None
    else:
        elixir_troops_levels = None

    dark = [troop for troop in player.home_troops if troop.name in dark_troops]
    b = 0
    if dark:
        for x in dark:
            emoji = emojis.home_dark_troops[x.name]
            levels_max = dark_troops_max(player.town_hall)
            levels_m = levels_max[x.name]
            if x.level == levels_m:
                pass
            else:
                b += 1
                if x.level > 9:
                    level = f'`{x.level}/{levels_m}`'
                else:
                    level = f'` {x.level}/{levels_m} `'
                dark_troops_levels += f'{str(emoji)} {level}'
                if b == 4:
                    b = 0
                    dark_troops_levels += "\n"
        if len(dark_troops_levels) == 0:
            dark_troops_levels = None
    else:
        dark_troops_levels = None

    c = 0
    max_level = player_spell_max(player.town_hall)
    if player.spells:
        for spell in player.spells:
            emoji = emojis.spell_emojis[spell.name]
            level_m = max_level[spell.name]
            if spell.level == level_m:
                pass
            else:
                c += 1
                spell_levels += f"{str(emoji)}` {spell.level}/{level_m} `"
                if c == 4:
                    c = 0
                    spell_levels += "\n"
        if len(spell_levels) == 0:
            spell_levels = None
    else:
        spell_levels = None

    if player.heroes:
        max_level = home_hero_max(player.town_hall)
        for hero in player.heroes:
            if hero.name in home_heroes:
                level_m = max_level[hero.name]
                emoji = emojis.heroes[hero.name]
                if hero.level == level_m:
                    pass
                else:
                    home_heroes_levels += f"{str(emoji)} `{hero.level}/{level_m}`"
        if len(home_heroes_levels) == 0:
            home_heroes_levels = None
    else:
        home_heroes_levels = None

    if player.hero_pets:
        for pet in player.hero_pets:
            if pet.level == pet.max_level:
                continue
            level = f'`{pet.level}/{pet.max_level}`'
            player_pets += f"{emojis.pets[pet.name]} {level} "
    else:
        player_pets = None

    if player.heroes:
        for hero in player.heroes:
            if hero.name in builder_hero:
                emoji = emojis.heroes[hero.name]
                max_level = builder_hero_max(player.builder_hall)
                if hero.level == max_level:
                    pass
                else:
                    builder_hero_level += f"{str(emoji)} `{hero.level}/{max_level}`"
        if len(builder_hero_level) == 0:
            builder_hero_level = None
    else:
        builder_hero_level = None

    d = 0
    if player.builder_hall:
        if player.builder_troops:
            for troop in player.builder_troops:
                emoji = emojis.builder_base_troops[troop.name]
                max_troop = builder_troop_max(player.builder_hall)
                max_level = max_troop[troop.name]
                if troop.level == max_level:
                    pass
                else:
                    d += 1
                    if troop.level > 9:
                        level = f'`{troop.level}/{max_level}`'
                    else:
                        level = f'` {troop.level}/{max_level}`'
                    builder_troops_levels += f'{str(emoji)} {level}'
                    if d == 4:
                        d = 0
                        builder_troops_levels += "\n"
        if len(builder_troops_levels) == 0:
            builder_troops_levels = None
    else:
        builder_troops_levels = None

    e = 0
    sieges = [troop for troop in player.troops if troop.name in siege_machines]
    if sieges:
        for x in sieges:
            emoji = emojis.siege_machines[x.name]
            if x.level == x.max_level:
                pass
            else:
                e += 1
                siege_machine_levels += f"{str(emoji)}` {x.level}/{x.max_level} `"
                if e == 4:
                    e = 0
                    siege_machine_levels += "\n"
        if len(siege_machine_levels) == 0:
            siege_machine_levels = None
    else:
        siege_machine_levels = None
    colour = await colours.player_embed_colour(player.town_hall)

    if elixir_troops_levels == spell_levels == siege_machine_levels == home_heroes_levels == dark_troops_levels == \
            builder_troops_levels == builder_hero_level is None:
        e = discord.Embed(description='**Everything of laboratory is maxed....Go and wait for TH15 release**',
                          colour=colour)
        e.set_author(name=f'{player.name} {player.tag}',
                     icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        e.set_footer(text="\u200b", icon_url=url)
        return e
    elif elixir_troops_levels == spell_levels == siege_machine_levels == home_heroes_levels == dark_troops_levels is None:
        e = discord.Embed(description='**Home Base Army is maxed**', colour=colour)
        fields = [("**Builder Troops**", builder_troops_levels, False),
                  ("**Battle Machine**", builder_hero_level, False)]
        for name, value, inline in fields:
            if value is None:
                continue
            e.add_field(name=name, value=value, inline=inline)
        e.set_author(name=f'Upgradable Troops of {player.name}',
                     icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        e.set_footer(text="\u200b", icon_url=url)
        return e
    elif builder_troops_levels == builder_hero_level is None:
        e = discord.Embed(description='**Builder Base Army is maxed**', colour=colour)
        fields = [("**Elixir Troops**", elixir_troops_levels, False),
                  ("**Dark Troops**", dark_troops_levels, False),
                  ("**Spells**", spell_levels, False),
                  ("**Siege Machines**", siege_machine_levels, False),
                  ("**Heroes**", home_heroes_levels, False)]
        for name, value, inline in fields:
            if value is None:
                continue
            e.add_field(name=name, value=value, inline=inline)
        e.set_author(name=f'Upgradable Troops of {player.name}',
                     icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        e.set_footer(text="\u200b", icon_url=url)
        return e
    else:
        e = discord.Embed(colour=colour)
        fields = [("**Elixir Troops**", elixir_troops_levels, False),
                  ("**Dark Troops**", dark_troops_levels, False),
                  ("**Spells**", spell_levels, False),
                  ("**Siege Machines**", siege_machine_levels, False),
                  ("**Heroes**", home_heroes_levels, False),
                  ("Pets", player_pets, False),
                  ("**Builder Troops**", builder_troops_levels, False),
                  ("**Battle Machine**", builder_hero_level, False)]
        for name, value, inline in fields:
            if value is None:
                continue
            e.add_field(name=name, value=value, inline=inline)
        e.set_author(name=f'Upgradable Troops of {player.name}',
                     icon_url=f"{emojis.town_hall_thumbnail[player.town_hall]}")
        e.set_footer(text="\u200b", icon_url=url)
        return e
