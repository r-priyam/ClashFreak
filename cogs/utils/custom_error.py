from discord.ext import commands

"""ALL MY SHIT RESIDES IN HERE FOR ERRORS. I USE THIS TO MAKE MY CODE SHORTER....."""


class DatabaseError(commands.CheckFailure):
    pass


class WrongPosition(commands.CheckFailure):
    pass


class WrongTag(commands.CheckFailure):
    pass


class ZeroPosition(commands.CheckFailure):
    pass


class Negative(commands.CheckFailure):
    pass


class NotFound(commands.CheckFailure):
    pass


class InvalidArgument(commands.CheckFailure):
    pass


class DetailsNotFound(commands.CheckFailure):
    pass


class NotInCWLError(commands.CheckFailure):
    pass


class PrivateWarLog(commands.CheckFailure):
    pass
