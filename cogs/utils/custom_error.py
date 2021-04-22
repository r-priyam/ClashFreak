from discord.ext import commands


class NoClanError(commands.CheckFailure):
    pass


class PositionError(commands.CheckFailure):
    pass


class WrongTagError(commands.CheckFailure):
    pass


class ZeroPositionError(commands.CheckFailure):
    pass


class NegativeError(commands.CheckFailure):
    pass


class ClanNotFoundError(commands.CheckFailure):
    pass