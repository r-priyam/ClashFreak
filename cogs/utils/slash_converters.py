from __future__ import annotations

from discord.ext import commands


class UserArgumentParser:
    def __init__(self, bot, interaction) -> None:
        self.__bot = bot
        self._interaction = interaction
        self.data = interaction.data
        self.options = interaction.data.get("options")  # type: ignore

    def check_arguments(self) -> bool:
        if self.options and self.sub_name and len(self.options) > 2:
            raise commands.BadArgument("Please give only one optional argument.")
        if self.options and not self.sub_name and len(self.options) > 1:
            raise commands.BadArgument("Please give only one optional argument.")
        return True

    def name(self):
        if self.data:
            return self.data.get("name")

    def sub_name(self):
        if self.data and self.options:
            if self.options[0].get("name") == "options":
                return self.options[0].get("value")
            return None

    @property
    def command_name(self) -> str:
        if not self.sub_name():
            return str(self.name())
        return f"{self.name()} {self.sub_name()}"

    @property
    def _args(self):
        if self.check_arguments() and self.options and self.sub_name and len(self.options) > 1:
            return str(self.options[1].get("value"))
        if self.check_arguments() and self.options:
            return self.options[0].get("value")
        if not self.options:
            return None
