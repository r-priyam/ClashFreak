from datetime import datetime

import coc
import discord
import pytz
from discord.ext import commands, tasks

from cogs.utils.colours import clan_embed_colour
from cogs.utils.emojis import town_hall_emojis, blue_numbers
from cogs.utils.time_danny import human_timedelta

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'
IST = pytz.timezone('Asia/Kolkata')


class cwl_war_events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_cwl_war.start()

    def cog_unload(self):
        self.check_cwl_war.cancel()

    @tasks.loop(minutes=30)
    async def check_cwl_war(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch("SELECT clan_tag from clan_war_feed WHERE channel_id IS NOT NULL AND message_1 IS NULL")
        for x in [n[0] for n in query]:
            query = await self.bot.db.fetch(
                "SELECT channel_id from clan_war_feed WHERE clan_tag = $1", x)
            try:
                war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
            except coc.PrivateWarLog:
                continue
            if war.is_cwl:
                response = {}
                for member in war.clan.members:
                    th = member.town_hall
                    if th not in response:
                        response[member.town_hall] = 0
                    response[member.town_hall] += 1
                b = ""
                for i in response:
                    a = response[i]
                    emoji = town_hall_emojis[i]
                    emoji_number = blue_numbers[a]
                    b += f"{emoji} {emoji_number} "
                response1 = {}
                for member in war.opponent.members:
                    th = member.town_hall
                    if th not in response1:
                        response1[th] = 0
                    response1[th] += 1
                c = ""
                for i in response1:
                    a = response1[i]
                    emoji = town_hall_emojis[i]
                    emoji_number = blue_numbers[a]
                    c += f"{emoji} {emoji_number} "
                colour = await clan_embed_colour(war.clan.level)
                time = f'{human_timedelta(war.start_time.time, brief=True, suffix=True)} for Battle day'
                e = discord.Embed(title="", colour=colour, timestamp=datetime.utcnow())
                e.set_author(name=f"{war.clan.name}", url=war.clan.share_link, icon_url=war.clan.badge.url)
                e.add_field(name="War Against:", value=f"{war.opponent.name} - {war.opponent.tag}",
                            inline=False)
                e.add_field(name="War State:",
                            value=f"Preparation Day\n<:members:782883609036062740> {war.team_size} vs {war.team_size}\n"
                                  f":clock1: {time}", inline=False)
                e.add_field(name="Roaster", value=f"**{war.clan.name}**\n{b[:]}\n**{war.opponent.name}**\n{c[:]}",
                            inline=False)
                e.set_footer(text=f"Round #1", icon_url=url)
                m = await self.bot.get_channel([n[0] for n in query][0]).send(embed=e)
                query_update = "UPDATE clan_war_feed SET update=$1, message_1=$2 WHERE clan_tag=$3"
                await self.bot.db.execute(query_update, True, m.id, x)
                self.bot.war_tags.append(x)
        print('Checked Clans CWL War!')


def setup(bot):
    bot.add_cog(cwl_war_events(bot))