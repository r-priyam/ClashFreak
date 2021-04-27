from discord.ext import commands

"""ALL MY SHIT RESIDES IN HERE FOR ERRORS. I USE THIS TO MAKE MY CODE SHORTER....."""


class DatabaseError(commands.CheckFailure):
    pass


class WrongPositionError(commands.CheckFailure):
    pass


class WrongTagError(commands.CheckFailure):
    pass


class ZeroPositionError(commands.CheckFailure):
    pass


class NegativeError(commands.CheckFailure):
    pass


class NotFoundError(commands.CheckFailure):
    pass


class InvalidArgumentError(commands.CheckFailure):
    pass


class DetailsNotFoundError(commands.CheckFailure):
    pass


class NotInCWLError(commands.CheckFailure):
    pass


class PrivateWarLogError(commands.CheckFailure):
    pass
