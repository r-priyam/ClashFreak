import logging
import discord
from datetime import datetime
from cogs.utils.time_danny import human_timedelta
import coc
from discord.ext import commands, tasks

log = logging.getLogger(__name__)


class experiment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.clan_embed_sync = datetime.utcnow()
        bot.clan_donation_board = datetime.utcnow()
        bot.war_feed_sync = datetime.utcnow()
        bot.last_online_sync = datetime.utcnow()
        self.stat.start()

    @commands.command()
    async def test(self, ctx):
        clan = await self.bot.coc.get_clan('#LVLY9CCY')
        abc = {}
        async for member in clan.get_detailed_members():
            try:
                abc[member.tag] += {"donation": member.donations, "receive": member.received}
            except KeyError:
                abc[member.tag] = {"donation": member.donations, "receive": member.received}
        print(abc.get('#8YJ8CRQVG')['donation'])

    @tasks.loop(minutes=20)
    async def stat(self):
        await self.bot.wait_until_ready()
        players = await self.bot.db.fetch("SELECT tag FROM players")
        clans = await self.bot.db.fetch("SELECT tag FROM clans")
        embeds = await self.bot.db.fetch("SELECT clan_tag FROM clanmessage WHERE channel_id IS NOT NULL")
        donation_boards = await self.bot.db.fetch("SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL")
        war_feeds = await self.bot.db.fetch("SELECT clan_tag FROM clan_war_feed WHERE channel_id IS NOT NULL")

        last_synced = f"<:01:813801187727245422> Clan Embed - {human_timedelta(self.bot.clan_embed_sync, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:02:813801187992141824> Clan Donation Board - {human_timedelta(self.bot.clan_embed_sync, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:03:813801187882172466> Clan War Feed - {human_timedelta(self.bot.clan_embed_sync, accuracy=None, brief=False, suffix=False)}\n" \
                      f"<:04:813801188809375764> Clan Last Online Board - {human_timedelta(self.bot.clan_embed_sync, accuracy=None, brief=False, suffix=False)}"

        count_stats = f"<:01:813801187727245422> Total Players Account Linked - {len([n[0] for n in players])}\n" \
                      f"<:02:813801187992141824> Total Clans Linked - {len([n[0] for n in clans])}\n" \
                      f"<:03:813801187882172466> Total Clan Embeds - {len([n[0] for n in embeds])}\n" \
                      f"<:04:813801188809375764> Total Clan Member Logs - {len(self.bot.clan_member_logs_tags)}\n" \
                      f"<:05:813801189417156638> Total Clan Donation Boards - {len([n[0] for n in donation_boards])}\n" \
                      f"<:06:813801188810162187> Total Clan Games Board - {len(self.bot.clan_games_tags)}\n" \
                      f"<:07:813801189622939648> Total War Feeds - {len([n[0] for n in war_feeds])}\n" \
                      f"<:08:813801189401034812> Total Last Online Boards - {len(self.bot.last_online_tags)}"

        embed = discord.Embed(colour=0x7289da, timestamp=datetime.utcnow())
        embed.add_field(name="Sync Stats", value=last_synced, inline=False)
        embed.add_field(name="Count Stats", value=count_stats, inline=False)
        embed.set_footer(text="Last Updated")
        channel = self.bot.get_channel(822354981721210910)
        message = await channel.fetch_message(822365050353352704)
        await message.edit(embed=embed)


def setup(bot):
    bot.add_cog(experiment(bot))
