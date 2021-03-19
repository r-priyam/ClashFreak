import discord
import time
import pytz
import logging
import coc
import asyncio
from datetime import datetime
from discord.ext import tasks, commands
from apscheduler.triggers.cron import CronTrigger
from cogs.utils.player_helper import home_hero_max
from cogs.utils.colours import clan_embed_colour
from cogs.utils.tasks_helper import embed_update, donation_board
from cogs.utils.emojis import league, heroes, town_hall_emojis, labels, town_hall_thumbnail

logging.getLogger(__name__)
IST = pytz.timezone('Asia/Kolkata')


class Background_Management(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.clan_embed.start()
        self.donation_board.start()
        self.clan_trophies.start()
        self.bot.coc_events.add_events(self.on_clan_member_join)
        self.bot.coc_events.add_events(self.on_clan_member_leave)
        self.bot.scheduler.add_job(self.check_last_online, CronTrigger(hour='18', minute='45', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.new_board, CronTrigger(day="22", hour='01', minute='30', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.delete_cg_data, CronTrigger(day="22", hour='01', minute='50', second='00', timezone=IST))
        self.bot.scheduler.add_job(self.reset_cg_data, CronTrigger(day="22", hour='02', minute='00', second='00', timezone=IST))

    def cog_unload(self):
        self.bot.coc_events.remove_events(self.on_clan_member_join,
                                          self.on_clan_member_leave)
        self.clan_embed.cancel()
        self.donation_board.cancel()
        self.bot.scheduler.remove_job(self.new_board,
                                      self.reset_cg_data)

    async def new_board(self):
        query = await self.bot.db.fetch("SELECT clan_tag, channel_id from clan_cg_board WHERE channel_id IS NOT NULL")
        clan_details = {n["clan_tag"]: n["channel_id"] for n in query}
        for x, y in clan_details.items():
            clan = await self.bot.coc_events_imp.get_clan(x)
            e = discord.Embed(description=f"Clan Games scoreboard for {datetime.now().strftime('%B')}.\n"
                                          f"Data will be updated soon!", colour=0x7289da)
            e.set_author(name=clan.name, icon_url=clan.badge.url)
            try:
                await asyncio.sleep(0.5)
                m = await self.bot.get_channel(y).send(embed=e)
                await self.bot.db.execute("UPDATE clan_cg_board SET message_id=$1 WHERE clan_tag=$2", m.id, x)
            except AttributeError:
                pass
            except discord.errors.Forbidden as e:
                print(e)
            except discord.errors.NotFound as e:
                print(e)
        print('All new board have been implemented and database updated')

    async def delete_cg_data(self):
        await self.bot.db.execute("""DELETE FROM clan_games_points WHERE player_name IS NOT NULL""")
        print('All clan games point deleted')

    async def reset_cg_data(self):
        print('Clan games data reset started')
        start = time.perf_counter()
        cg_board = await self.bot.db.fetch("SELECT clan_tag from clan_cg_board WHERE channel_id IS NOT NULL")
        player_tags = []
        async for clan in self.bot.coc_events_imp.get_clans((n[0] for n in cg_board)):
            player_tags.extend((p.tag for p in clan.members))
        async for player in self.bot.coc_events_imp.get_players(player_tags):
            await self.bot.db.execute("""INSERT INTO clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag)VALUES
                     ($1, $2, $3, $4, $5, $6, $7, $8) ON CONFLICT DO NOTHING""",
                                      player.name, player.tag, player.get_achievement("Games Champion").value,
                                      datetime.utcnow().strftime("%B"), 0, datetime.utcnow(), player.clan.name, player.clan.tag)
        print(f'CG data reset done {(time.perf_counter() - start)*1000}ms')
        self.bot.load_extension("cogs.games")
        print("Clan games loaded!")

    async def check_last_online(self):
        print('Player clans check for last online data started')
        start = time.perf_counter()
        query = await self.bot.db.fetch("SELECT player_tag from last_online_data")
        async for player in self.bot.coc_events_imp.get_players([n[0] for n in query]):
            if player.clan:
                await self.bot.db.execute("UPDATE last_online_data SET clan_tag=$1, clan_name=$2 WHERE player_tag=$3",
                                                      player.clan.tag, player.clan.name, player.tag)
            else:
                await self.bot.db.execute("UPDATE last_online_data SET clan_tag=$1, clan_name=$1 WHERE player_tag=$2",
                                          None, player.tag)
        query = await self.bot.db.fetch("SELECT clan_tag from clan_last_online_board WHERE channel_id IS NOT NULL")
        async for clan in self.bot.coc_events_imp.get_clans([n[0] for n in query]):
            for member in clan.members:
                await self.bot.db.execute("INSERT INTO last_online_data (clan_name, clan_tag, player_name, player_tag)"
                "VALUES ($1, $2, $3, $4) ON CONFLICT DO NOTHING", clan.name, clan.tag, member.name, member.tag)
        print(f'Last online members check done in {(time.perf_counter() - start) * 1000}ms')
        self.bot.reload_extension("cogs.last_online")

    @tasks.loop(minutes=40)
    async def clan_embed(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch("""SELECT clan_tag FROM clanmessage WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            for x in [n[0] for n in conn]:
                clan = await self.bot.coc_events.get_clan(x)
                query = await self.bot.db.fetch("SELECT requirements, channel_id, message_id from clanmessage where clan_tag=$1", x)
                message_to_update = await embed_update(clan, [n[0] for n in query][0])
                try:
                    channel = self.bot.get_channel([n[1] for n in query][0])
                    await asyncio.sleep(2)
                    message = await channel.fetch_message([n[2] for n in query][0])
                    await message.edit(embed=message_to_update)
                except discord.errors.NotFound as e:
                    print(f'{e} Channel id - {[n[1] for n in query][0]}, message id - {[n[2] for n in query][0]}')
                except AttributeError as e:
                    print(f'{e} Channel id - {[n[1] for n in query][0]}, message id - {[n[2] for n in query][0]}')
            self.bot.clan_embed_sync = datetime.utcnow()

    @tasks.loop(minutes=30)
    async def clan_trophies(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch("""SELECT clan_tag FROM clan_trophies_board WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            clan_tags = [n[0] for n in conn]
            for x in clan_tags:
                clan = await self.bot.coc_events.get_clan(x)
                query = await self.bot.db.fetch("SELECT channel_id, message_id from clan_trophies_board where clan_tag=$1", x)
                e = ""
                i = 00
                colour = await clan_embed_colour(clan.level)
                async for player in clan.get_detailed_members():
                    i += 0o1
                    name = player.name
                    attack_win = player.attack_wins
                    defense_win = player.defense_wins
                    e += f'{i:<2} {player.trophies:<5} {attack_win:<4} {defense_win:<4} {name:<2} \n'
                embed = discord.Embed(description=f'```#️⃣  🏆  AW   DW    In Game Name\n{e}```', colour=colour,
                                      timestamp=datetime.utcnow())
                embed.set_author(name=f"{clan.name} - {clan.tag}", icon_url=clan.badge.url)
                embed.set_footer(icon_url=self.bot.user.avatar_url, text="Last Updated")
                try:
                    await asyncio.sleep(2)
                    channel = self.bot.get_channel(*[n[0] for n in query])
                    message = await channel.fetch_message(*[n[1] for n in query])
                    await message.edit(embed=embed)
                except discord.errors.NotFound:
                    pass

    @tasks.loop(minutes=60)
    async def donation_board(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            pass
        else:
            conn = await self.bot.db.fetch(
                """SELECT clan_tag FROM clan_donation_board WHERE clan_tag LIKE '#%'AND channel_id IS NOT NULL""")
            for x in [n[0] for n in conn]:
                clan = await self.bot.coc_events.get_clan(x)
                update = await donation_board(clan)
                query = await self.bot.db.fetch("SELECT channel_id, message_id, message_id_2 from clan_donation_board where clan_tag=$1", x)
                if clan.member_count <= 30:
                    if not [n[2] for n in query][0]:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=update[0])
                        except discord.errors.Forbidden:
                            print(f'Not having access to - {[n[1] for n in query][0]}')
                            pass
                        except AttributeError:
                            pass
                    else:
                        try:
                            await asyncio.sleep(2)
                            d_channel = self.bot.get_channel([n[0] for n in query][0])
                            d_message = await d_channel.fetch_message([n[2] for n in query][0])
                            await d_message.delete()
                            query_update = "UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2"
                            await self.bot.db.execute(query_update, None, x)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            await message.edit(embed=update[0])
                        except discord.errors.Forbidden:
                            print(f'Not having access to - {[n[1] for n in query][0]}')
                        except AttributeError:
                            pass
                else:
                    if not [n[2] for n in query][0]:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message = await channel.fetch_message([n[1] for n in query][0])
                            m2 = await channel.send(embed=update[1])
                            query_update = "UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2"
                            await self.bot.db.execute(query_update, m2.id, x)
                            await message.edit(embed=update[0])
                        except discord.errors.Forbidden:
                            print(f'Not having access to - {[n[1] for n in query][0]}')
                            pass
                        except AttributeError:
                            pass
                    else:
                        try:
                            await asyncio.sleep(2)
                            channel = self.bot.get_channel([n[0] for n in query][0])
                            message_1 = await channel.fetch_message([n[1] for n in query][0])
                            message_2 = await channel.fetch_message([n[2] for n in query][0])
                            await message_1.edit(embed=update[0])
                            await message_2.edit(embed=update[1])
                        except discord.errors.Forbidden:
                            print(f'Not having access to - {[n[1] for n in query][0]}')
                            pass
                        except discord.errors.NotFound as e:
                            print(f'{e} Channel id - {[n[0] for n in query][0]}, message id - {[n[1] for n in query][0]}')
                        except AttributeError as e:
                            print(f'{e} Channel id - {[n[0] for n in query][0]}, message id - {[n[1] for n in query][0]}')
            self.bot.clan_donation_board = datetime.utcnow()

    @coc.ClanEvents.member_join()
    async def on_clan_member_join(self, member, clan):
        home_heroes_levels = ""
        home_hero = ["Barbarian King", "Archer Queen", "Grand Warden", "Royal Champion"]
        query = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag=$1", clan.tag)
        if None in [n[0] for n in query]:
            pass
        else:
            player = await self.bot.coc_events.get_player(member.tag)
            if player.heroes:
                brk = 0
                max_level = await home_hero_max(player.town_hall)
                for hero in player.heroes:
                    if hero.name in home_hero:
                        brk += 1
                        level_m = max_level[hero.name]
                        emoji = heroes[hero.name]
                        home_heroes_levels += " {} `{}/{}` ".format(str(emoji), hero.level, level_m)
                        if brk == 3:
                            brk = 0
                            home_heroes_levels += "\n"
            else:
                home_heroes_levels = "`No Heroes`"

            lab = ""
            a = [label.name for label in player.labels]
            if not a:
                lab = "`No Labels`"
            else:
                for b in a:
                    lab += f"{labels[b]} `{b}`\n"

            try:
                embed = discord.Embed(
                    description=f"**[{player.name} - {player.tag}]({player.share_link})**\n"
                                f"<:xp:771745710739423242> `{player.exp_level}` {league[player.league.name]} `{player.trophies}`"
                                f" <:star:782926575578382386> `{player.war_stars}`"
                                f" \n\n{home_heroes_levels}\n\n"
                                f"{lab}\n**Attacks Won/Defenses Won**\n`{player.attack_wins}/{player.defense_wins}`",
                    colour=0x33cc33,
                    timestamp=datetime.utcnow())
                embed.set_thumbnail(url=town_hall_thumbnail[player.town_hall])
                embed.set_footer(text=f"Joined {clan.name}", icon_url=clan.badge.small)
                await asyncio.sleep(2)
                await self.bot.get_channel(*[n[0] for n in query]).send(embed=embed)
            except AttributeError:
                pass

    @coc.ClanEvents.member_leave()
    async def on_clan_member_leave(self, member, clan):
        query = await self.bot.db.fetch("SELECT channel_id FROM clan_member_log WHERE clan_tag=$1", clan.tag)
        player = await self.bot.coc_events.get_player(member.tag)
        if None in [n[0] for n in query]:
            pass
        else:
            room_id = [n[0] for n in query]
            pos = {"Leader": "<:leader:787700344788484104>",
                   "Co-Leader": "<:co:787700369156210688>",
                   "Elder": "<:elder:787700394415095860>",
                   "Member": "<:member:787700421493391390>"
                   }
            try:
                embed = discord.Embed(
                    description=f"**[{member.name} - {member.tag}]({member.share_link})**\n"
                                f"{town_hall_emojis[player.town_hall]} {league[member.league.name]} `{member.trophies}`"
                                f"{pos[str(member.role)]} {str(member.role)} <:donations:787725299721961472> "
                                f"<:donated:787717758762745916> {member.donations} | {member.received} <:received:787717758959091763>",
                    colour=0xd52929,
                    timestamp=datetime.utcnow())
                embed.set_footer(text=f"Left {clan.name}", icon_url=clan.badge.small)
                await asyncio.sleep(2)
                await self.bot.get_channel(*room_id).send(embed=embed)
            except AttributeError:
                pass


def setup(bot):
    bot.add_cog(Background_Management(bot))