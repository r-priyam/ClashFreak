import coc
import discord
from coc import utils
from discord.ext import commands

from cogs.utils.custom_error import DatabaseError, ZeroPositionError, DetailsNotFoundError, WrongPositionError, NotFoundError, \
    PrivateWarLogError, InvalidArgumentError, NegativeError, WrongTagError
from cogs.utils.error_handler import custom_error_handler
from cogs.utils.time_danny import human_timedelta
from cogs.utils.war_helper import war_attack, clan_war


class War(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
            return False
        return True

    async def cog_command_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)

        if isinstance(error, DatabaseError):
            embed = discord.Embed(title="Error",
                                  description=f"No Clan is Linked to your profile or to this channel. To link one please do "
                                              f"`{ctx.prefix}add clan #ClanTag` for Profile and `{ctx.prefix}link #ClanTag` "
                                              f"for channel.\nTo look for an individual clan run "
                                              f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`",
                                  colour=ctx.red)
            await ctx.send(embed=embed)
        elif isinstance(error, ZeroPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongPositionError):
            embed = ctx.error_helper.error_embed(
                description=f"No clan is linked at the position you have provided to your profile. Run `{ctx.prefix}userinfo` to check the "
                            f"position of linked clans. To link a new clan use `{ctx.prefix}add clan #ClanTag`")
            await ctx.send(embed=embed)
        elif isinstance(error, NegativeError):
            embed = ctx.error_helper.error_embed(
                description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
            await ctx.send(embed=embed)
        elif isinstance(error, WrongTagError):
            embed = ctx.error_helper.error_embed(
                                  description="You didn't give me a proper tag, Please check your tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, NotFoundError):
            embed = ctx.error_helper.error_embed(
                                  description="Clan for the provided tag doesn't exist. Please check your tag!")
            await ctx.send(embed=embed)
        elif isinstance(error, PrivateWarLogError):
            embed = ctx.error_helper.error_embed(
                                  description="Private War Log!!")
            await ctx.send(embed=embed)
        elif isinstance(error, DetailsNotFoundError):
            embed = ctx.error_helper.error_embed(description="Can't find any Clan linked for the user in my database..")
            await ctx.send(embed=embed)
        elif isinstance(error, InvalidArgumentError):
            embed = ctx.error_helper.error_embed(description="Looks like an invalid argument!")
            await ctx.send(embed=embed)
        elif isinstance(error, commands.BotMissingPermissions):
            await ctx.send(str(error))
        elif isinstance(error, commands.CommandOnCooldown):
            if await ctx.bot.is_owner(ctx.author):
                return await ctx.reinvoke()
            return await ctx.send(f"**{str(error)}**")
        elif isinstance(error, coc.HTTPException):
            return await ctx.send(f"COC API returned {error.message}. "
                                  f"If this continues then please join the support server!")
        else:
            await custom_error_handler(ctx, error)

    @staticmethod
    async def user_clan(ctx, clan_tag=None, position=None):
        query = """SELECT tag FROM clans WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)

        query_channel = """SELECT clan_tag FROM channel_link WHERE channel_id = $1"""
        fetch_channel = await ctx.bot.db.fetch(query_channel, ctx.channel.id)
        if clan_tag is position is None:
            if not fetch_channel:
                if not fetch:
                    raise DatabaseError()
                else:
                    clan_tag = [n[0] for n in fetch][0]
            else:
                clan_tag = [n[0] for n in fetch_channel][0]
            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise NotFoundError()
            except coc.PrivateWarLog:
                raise PrivateWarLogError()
            return war
        elif clan_tag is not position is None:
            if clan_tag.isdigit() and len(str(clan_tag)) < 3:
                if int(clan_tag) == 0:
                    raise ZeroPositionError()
                if not fetch:
                    raise DatabaseError()
                try:
                    clan_tag = [n[0] for n in fetch][int(clan_tag) - 1]
                except IndexError:
                    raise WrongPositionError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                return war
            elif clan_tag.isdigit() and len(str(clan_tag)) > 13:
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                fetch = await ctx.db.fetch(query, int(clan_tag))
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                return war
            elif clan_tag.startswith('<@') and clan_tag.endswith('>'):
                query = """SELECT tag FROM clans WHERE user_id = $1"""
                try:
                    fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]))
                except ValueError:
                    raise InvalidArgumentError()
                if not fetch:
                    raise DetailsNotFoundError()
                clan_tag = [n[0] for n in fetch][0]
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                return war
            elif clan_tag[0] == '-':
                raise NegativeError()
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    raise WrongTagError()
                try:
                    war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
                except coc.NotFound:
                    raise NotFoundError()
                except coc.PrivateWarLog:
                    raise PrivateWarLogError()
                return war
        else:
            query = """SELECT tag FROM clans WHERE user_id = $1"""
            try:
                fetch = await ctx.db.fetch(query, int(clan_tag[2:-1]) if clan_tag.startswith('<@') else int(clan_tag))
            except ValueError:
                raise InvalidArgumentError()
            if not fetch:
                raise DetailsNotFoundError()
            else:
                try:
                    clan_tag = [n[0] for n in fetch][int(position) - 1]
                except IndexError:
                    raise DetailsNotFoundError()
            try:
                war = await ctx.coc.get_current_war(clan_tag, cwl_round=coc.WarRound.current_preparation)
            except coc.NotFound:
                raise NotFoundError()
            except coc.PrivateWarLog:
                raise PrivateWarLogError()
            return war

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def war(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        data = await clan_war(war)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        await msg.edit(embed=data)

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def remaining(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        embed = discord.Embed(description="Fetching Data <a:loading:784651381419409408>", colour=ctx.green)
        msg = await ctx.send(embed=embed)
        data = await war_attack(war)
        await msg.edit(embed=data)

    @staticmethod
    async def war_attack_say(ctx, war):
        if war.is_cwl:
            return await ctx.send(f'Is clan doing CWL? Run {ctx.prefix}help cwl for CWL commands.')
        if war is None:
            return await ctx.send(f"Looks like Clan isn't in war or Clan in CWL? Please run {ctx.prefix}help cwl for CWL "
                                  "commands.")
        else:
            if war.state == "notInWaR":
                return await ctx.send(f"**Seems that clan is Currently not in War!**")
            if war.state == "preparation":
                return await ctx.send(f"**{war.clan.name} is Currently in Preparation Day Against {war.opponent.name}**")
            status_message = ""
            if war.state == 'inWar':
                state = "Battle Day"
                war_timer = f"War Ends In: {human_timedelta(war.end_time.time, suffix=False)}"
                if war.status == 'winning':
                    status_message = "You're Winning The War!"
                elif war.status == 'tied':
                    status_message = "War Tied!"
                elif war.status == 'losing':
                    status_message = "You're Losing The War!"
            else:
                state = "War Ended"
                war_timer = f"War Ended: {human_timedelta(war.end_time.time, suffix=False)} Ago!"
                if war.status == 'won':
                    status_message = "You Won The War!"
                elif war.status == 'tie':
                    status_message = "War Tied!"
                elif war.status == 'lost':
                    status_message = "You Lost The War!"

            war_clan_destruction = f"{war.clan.destruction:.2f}"
            war_oppo_destruction = f"{war.opponent.destruction:.2f}"
            message = f"**{war.clan.name}** vs **{war.opponent.name}**\n" \
                      f"**War State: {state}**\n" \
                      f"**War Size: {war.team_size} vs {war.team_size}**\n" \
                      f"**{war_timer}**\n" \
                      f"**Stars:**  `{war.clan.stars}⭐` | `{war.opponent.stars}⭐`\n" \
                      f"**Destruction:**  `{war_clan_destruction}` | `{war_oppo_destruction:<6}`\n" \
                      f"**Attacks Used:** `{war.clan.attacks_used}` | `{war.opponent.attacks_used}`\n" \
                      f"**{status_message}**"

            data = []
            attacks = {}
            for attack in war.clan.attacks:
                data.append((attack.attacker.name, attack.attacker_tag, attack.stars, attack.destruction))

            for name, tag, stars, percentage in data:
                if tag in attacks:
                    attack_one = attacks.get(tag)
                    attacks[tag] = {"name": name, "first_attack": stars, "first_destruction": f'{percentage}%',
                                    "second_attack": attack_one["first_attack"],
                                    "second_destruction": f'{attack_one["first_destruction"]}'}
                else:
                    attacks[tag] = {"name": name, "first_attack": stars, "first_destruction": f'{percentage}%',
                                    "second_attack": 0, "second_destruction": 000}

            data = []
            max_lines = 26
            lines = f"**` # `**  **`Attack 1   Attack 2 `** **`     IGN       `**\n"
            for member in war.clan.members:
                values = attacks.get(member.tag, None)
                try:
                    if values['first_attack']:
                        attack1 = f"{values['first_attack']} | {values['first_destruction']}"
                    else:
                        attack1 = "x | xxxx "
                except TypeError:
                    attack1 = "x | xxxx "

                try:
                    if values['second_attack']:
                        attack2 = f"{values['second_attack']} | {values['second_destruction']}"
                    else:
                        attack2 = "x | xxxx "
                except TypeError:
                    attack2 = "x | xxxx "

                if len(lines.splitlines()) >= max_lines:
                    data.append(lines)
                    lines = ""
                lines += f"`{member.map_position:^3}`  `{attack1:<9}  {attack2:<9}` `{member.name:<15}`\n"
            if lines:
                data.append(lines)
            await ctx.send(message)
            await ctx.send(data[0])
            try:
                await ctx.send(data[1])
            except IndexError:
                return

    @commands.command()
    @commands.cooldown(3, 10, commands.BucketType.user)
    async def attacks(self, ctx, clan_tag=None, position=None):
        war = await self.user_clan(ctx, clan_tag, position)
        await self.war_attack_say(ctx, war)

    @attacks.before_invoke
    async def attacks_invoke(self, ctx):
        await ctx.trigger_typing()


def setup(bot):
    bot.add_cog(War(bot))
