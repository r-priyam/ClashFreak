from __future__ import annotations


class UserArgumentParser:
    def __init__(self, bot, interaction) -> None:
        self.bot = bot
        self.interaction = interaction
        self.data = self.interaction.data
        self.options = self.interaction.data.get("options")  # type: ignore
        self.command = self._command()
        self.cog = self._cog()
        self.args = self._args()

    def check_arguments(self):
        if self.options and self.sub_name and len(self.options) > 2:
            return "Please give only one optional argument."
        if self.options and len(self.options) > 1:
            return "Only expected one argument"

    def name(self):
        if self.data:
            return self.data.get("name")

    def sub_name(self):
        if self.data and self.options:
            if self.options[0].get("name") == "options":
                return self.options[0].get("value")
            return ""

    @property
    def command_name(self) -> str:
        if not self.sub_name():
            return str(self.name())
        return f"{self.name()} {self.sub_name()}"

    def _command(self):
        return self.bot.get_command(self.command_name)

    def _cog(self):
        return self._command().cog

    def _args(self):
        self.check_arguments()
        return None
