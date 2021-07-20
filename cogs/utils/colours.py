async def clan_embed_colour(level):
    if level in [1, 2, 3, 4]:
        return 0x8D7240
    elif level in [5, 6, 7, 8, 9]:
        return 0x5B6678
    elif level in [10, 11]:
        return 0xFFD700
    elif level in [12, 13]:
        return 0xE74BE7
    elif level in [14, 15]:
        return 0x262626
    elif level in [16, 17]:
        return 0xA90D00
    elif level in [18, 19]:
        return 0xDC9500
    elif level > 20:
        return 0x590099
    else:
        return 0x3498db


async def player_embed_colour(level):
    if level <= 8:
        return 0xE69500
    elif level == 9:
        return 0x333333
    elif level == 10:
        return 0xFF471A
    elif level == 11:
        return 0xFFD700
    elif level == 12:
        return 0x1A8CFF
    elif level == 13:
        return 0x1A53FF
    else:
        return 0x2EB82E
