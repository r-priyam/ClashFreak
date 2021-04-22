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
