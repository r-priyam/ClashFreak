import time

import discord
from discord.ext import commands, tasks

import config

API_KEY = (
    "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlc"
    "mNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6Ijk4MWI5ZDM5LTQ5YzAtNDkzZi1hMjhiLTlmMDUzNTZmMTZmMCIsImlhdCI6MTY"
    "zMTg3NTc4Mywic3ViIjoiZGV2ZWxvcGVyL2MzNjQzMTllLTA5NGUtZjc5MC0wZmJlLTZhODdlMjY3OWY4MiIsInNjb3BlcyI6WyJjbGFzaCJdLCJsa"
    "W1pdHMiOlt7InRpZXIiOiJkZXZlbG9wZXIvc2lsdmVyIiwidHlwZSI6InRocm90dGxpbmcifSx7ImNpZHJzIjpbIjg4LjE5OC4yMDIuMjExIl0sInR"
    "5cGUiOiJjbGllbnQifV19.gZOSPVQNLY4nrEfYY8DAJkxxXoe9x5xAYFMosX1rpxId5nAcstqyid2S2QrEan-dOxVC0LeS5EstXpaxcD1Aag"
)


class ApiReporter(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot
        # self.response_check.start()

    def cog_unload(self):
        self.response_check.cancel()

    async def get_response_times(self):
        api_url = "https://api.clashofclans.com/v1/"
        clan_url = f"{api_url}clans/%23LVLY9CCY"
        player_url = f"{api_url}players/%23PCQRL2Y9Y"
        war_url = f"{api_url}clans/%238UQC2RVY/currentwar"
        headers = {"Accept": "application/json", "Authorization": f"Bearer {API_KEY}"}

        # clan endpoint
        start = time.perf_counter()
        await self.bot.session.get(clan_url, headers=headers)
        clan_elapsed_time = (time.perf_counter() - start) * 1000

        # player endpoint
        start = time.perf_counter()
        await self.bot.session.get(player_url, headers=headers)
        player_elapsed_time = (time.perf_counter() - start) * 1000

        # current war endpoint
        start = time.perf_counter()
        await self.bot.session.get(war_url, headers=headers)
        war_elapsed_time = (time.perf_counter() - start) * 1000
        return clan_elapsed_time, player_elapsed_time, war_elapsed_time

    @discord.utils.cached_property
    def webhook(self):
        return discord.Webhook.partial(
            id=888368721129771029,
            token="Ybiz1E5VZ9LAtaEi4dDTkAQcdfkVzvheL-pd2a1dqSpe5yDw3E_i_292yEiwTiRp_4jZ",
            session=self.bot.session,
        )

    # @tasks.loop(minutes=10.0)
    async def response_check(self):
        if not config.live:
            return

        await self.bot.wait_until_ready()
        clan_list, player_list, war_list = [], [], []
        for _ in range(5):
            clan, player, war = await self.get_response_times()
            clan_list.append(clan)
            player_list.append(player)
            war_list.append(war)
        clan = sum(clan_list) / len(clan_list)
        player = sum(player_list) / len(player_list)
        war = sum(war_list) / len(war_list)

        embed = discord.Embed(
            title="API Latency Report", color=discord.Colour.greyple(), timestamp=discord.utils.utcnow()
        )
        embed.description = f"Clan: {clan:.2f}ms\nPlayer: {player:.2f}ms\nWar: {war:.2f}ms"
        await self.webhook.send(embed=embed)


def setup(bot):
    bot.add_cog(ApiReporter(bot))
