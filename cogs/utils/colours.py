async def clan_embed_colour(level):
    if level in [1, 2, 3, 4]:
        return 0x8d7240
    if level in [5, 6, 7, 8, 9]:
        return 0x5b6678
    if level in [10, 11]:
        return 0xffd700
    if level in [12, 13]:
        return 0xe74be7
    if level in [14, 15]:
        return 0x262626
    if level in [16, 17]:
        return 0xa90d00
    if level in [18, 19]:
        return 0xdc9500
    if level in [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35]:
        return 0x590099


async def player_embed_colour(level):
    if level in [1, 2, 3, 4, 5, 6, 7, 8]:
        return 0xe69500
    if level == 9:
        return 0x333333
    if level == 10:
        return 0xff471a
    if level == 11:
        return 0xffd700
    if level == 12:
        return 0x1a8cff
    if level == 13:
        return 0x1a53ff
    return 0x2eb82e
