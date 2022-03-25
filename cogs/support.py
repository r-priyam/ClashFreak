from __future__ import annotations

import discord
import orjson
from discord.ext import commands

from core import ClashFreak


class FaqSelect(discord.ui.Select):
    def __init__(self) -> None:
        super().__init__(
            custom_id="clashfreaksupportfaqs",
            placeholder="Please Select Your Question...",
            min_values=1,
            max_values=1,
            row=0,
        )
        self.__fill_options()

    def __fill_options(self) -> None:
        with open("data/questions.json", "r") as faq:
            faq_data = orjson.loads(faq.read())["faqs"]
        for data in faq_data:
            if not data["description"]:
                continue
            self.add_option(
                label=data["label"],
                value=data["value"],
                description=data["description"],
                emoji=discord.PartialEmoji(name=data["emoji"][0], id=data["emoji"][1]),
            )

    async def callback(self, interaction: discord.Interaction) -> None:
        assert self.view is not None
        value = self.values[0]
        with open("data/questions.json", "r") as faq:
            faq_data = orjson.loads(faq.read())["faqs"]
        for data in faq_data:
            if data["value"] == int(value):
                await interaction.response.send_message(data["answer"], ephemeral=True)


class FaqView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(FaqSelect())

    @classmethod
    async def start(cls, ctx):
        self = cls()
        embed = discord.Embed()
        embed.description = (
            "Frequently asked questions regarding bot and it's functionality. Please select your "
            "question in the drop down menu below and you will get your answer. If it doesn't solve "
            "your query then feel free to ask your question in <#788487485968744448>"
        )
        embed.title = "FAQ's"
        embed.color = 0x2874A6
        await ctx.send(embed=embed, view=self)
        return self


class Support(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot: ClashFreak = bot

    @commands.is_owner()
    @commands.command()
    async def faq(self, ctx):
        await FaqView.start(ctx)


async def setup(bot):
    if not bot.persistent_views_added:
        bot.add_view(FaqView())
        bot.persistent_views_added = True
    await bot.add_cog(Support(bot))
