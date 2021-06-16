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
