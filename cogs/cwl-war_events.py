import coc
import discord
import pytz
from datetime import datetime
from cogs.utils.emojis import townhall_emoji, th13numbers
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.colours import clan_embed_colour
from cogs.utils.time_danny import human_timedelta
from discord.ext import commands

url = 'https://cdn.discordapp.com/avatars/761457566169300992/925558c1c0ec99f79106a93e54733c01.webp?size=1024'
IST = pytz.timezone('Asia/Kolkata')


class cwl_war_events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.scheduler.add_job(self.check_cwl_war,
                                   CronTrigger(day="01, 02, 03, 04", minute='0, 30', second='00', timezone=IST))

    async def check_cwl_war(self):
        await self.bot.wait_until_ready()
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id from clan_war_feed WHERE channel_id IS NOT NULL AND UPDATE IS NOT NULL")
        for x in [n[0] for n in query]:
            war = await self.bot.coc_events_imp.get_current_war(x)
            if not war:
                war = await self.bot.coc.get_current_war(x, cwl_round=coc.WarRound.current_preparation)
                response = {}
                for member in war.clan.members:
                    th = member.town_hall
                    if th not in response:
                        response[th] = 0
                    response[th] += 1
                b = ""
                for i in response:
                    a = response[i]
                    emoji = townhall_emoji[i]
                    emoji_number = th13numbers[a]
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
                    emoji = townhall_emoji[i]
                    emoji_number = th13numbers[a]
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
                m = await self.bot.get_channel(*[n[1] for n in query]).send(embed=e)
                query_update = "UPDATE clan_war_feed SET update=$1, message_1=$2 WHERE clan_tag=$3"
                await self.bot.db.execute(query_update, True, m.id, x)


def setup(bot):
    bot.add_cog(cwl_war_events(bot))