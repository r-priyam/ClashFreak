import asyncio

import coc
import discord
from coc import utils
from discord.ext import commands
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

    @staticmethod
    async def account_error(ctx):
        embed = discord.Embed(title="Error",
                              description=f"No Clan is Linked to your profile. To link one please do "
                                          f"`{ctx.prefix}add clan #ClanTag`.\n To look for an individual clan run "
                                          f"`{ctx.prefix}{ctx.command.qualified_name} #ClanTag`",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def zero_position_error(ctx):
        e = discord.Embed(
            description=f"Positions start from 1 not from 0. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def position_error(ctx, pos):
        e = discord.Embed(
            description=f"No clan is linked at {pos} position in your Profile. Run `{ctx.prefix}userinfo` to check the "
                        f"position of linked clans. To link a new clan use `{ctx.prefix}add clan #ClanTag`")
        await ctx.send(embed=e)

    @staticmethod
    async def negative_error(ctx):
        e = discord.Embed(
            description=f"I don't take negative input. Run {ctx.prefix}help db for more help.")
        await ctx.send(embed=e)

    @staticmethod
    async def proper_tag_error(ctx):
        embed = discord.Embed(title="Error",
                              description="You didn't give me a proper tag, Please check your tag!",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @staticmethod
    async def not_found_error(ctx):
        embed = discord.Embed(title="Error",
                              description="Clan for the provided tag doesn't exist. Please check your tag!",
                              colour=ctx.red)
        await ctx.send(embed=embed)

    @commands.command()
    async def war(self, ctx, clan_tag=None, pos=None):
        """
        Gives information about a clan's current war.
        """
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
        else:
            if clan_tag is pos is None:
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag`"
                                                      f". To look for an individual clan please run ``{ctx.prefix}war #clantag``",
                                          colour=ctx.red)
                    await ctx.send(embed=embed)
                    return
                else:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[0]
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=ctx.green
                )
                msg = await ctx.send(embed=embed)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except (coc.PrivateWarLog, coc.NotFound) as error:
                    if error.__class__.__name__ == 'PrivateWarLog':
                        embed = discord.Embed(title="Error",
                                              description="Private War Log!!",
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        return
                    else:
                        embed = discord.Embed(title="Error",
                                              description="Clan for provided tag doesn't exist. Please check your tag!",
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        return
                data = await clan_war(war)
                await asyncio.sleep(0.3)
                try:
                    await msg.edit(embed=data)
                    return
                except discord.errors.HTTPException:
                    await msg.edit(embed=discord.Embed(
                        description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                return
            elif clan_tag is not pos is None:
                if clan_tag.isdigit():
                    pos = int(clan_tag)
                    if pos == 0:
                        e = discord.Embed(
                            description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                        await ctx.send(embed=e)
                        return
                    query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                    if not query:
                        embed = discord.Embed(title="Error",
                                              description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag`.` "
                                                          f"To look for an individual clan please run `{ctx.prefix}war #clantag`",
                                              colour=ctx.red)
                        await ctx.send(embed=embed)
                        return
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=ctx.green
                    )
                    msg = await ctx.send(embed=embed)
                    try:
                        db_tag = [n[0] for n in query]
                        clan = db_tag[pos - 1]
                    except IndexError:
                        e = discord.Embed(
                            description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans"
                                        f"To link a new base use `{ctx.prefix}add clan/c #clantag`")
                        await msg.edit(embed=e)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                    data = await clan_war(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=data)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return
                elif clan_tag[0] == '-':
                    e = discord.Embed(
                        description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                else:
                    clan_tag = coc.utils.correct_tag(clan_tag)
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=ctx.green
                    )
                    msg = await ctx.send(embed=embed)
                    if not utils.is_valid_tag(clan_tag):
                        embed = discord.Embed(title="Error",
                                              description="You didn't give me a proper tag! Please check your tag!",
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan_tag)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                    data = await clan_war(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=data)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return

    @commands.command()
    async def remaining(self, ctx, clan_tag=None, pos=None):
        if self.bot.maintenance is True:
            embed = discord.Embed(description='COC Api is under Maintenance.', colour=ctx.red)
            await ctx.send(embed=embed)
        else:
            if clan_tag is pos is None:
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag`."
                                                      f"To look for an individual clan please run `{ctx.prefix}attacks #clantag`",
                                          colour=ctx.red)
                    await ctx.send(embed=embed)
                    return
                else:
                    db_tag = [n[0] for n in query]
                    clan_tag = db_tag[0]
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=ctx.green
                )
                msg = await ctx.send(embed=embed)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except (coc.PrivateWarLog, coc.NotFound) as error:
                    if error.__class__.__name__ == 'PrivateWarLog':
                        embed = discord.Embed(title="Error",
                                              description="Private War Log!!",
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        return
                    else:
                        embed = discord.Embed(title="Error",
                                              description="Clan for provided tag doesn't exist. Please check your tag!",
                                              colour=ctx.red)
                        await msg.edit(embed=embed)
                        return
                message = await war_attack(war)
                await asyncio.sleep(0.3)
                try:
                    await msg.edit(embed=message)
                    return
                except discord.errors.HTTPException:
                    await msg.edit(embed=discord.Embed(
                        description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                return
            elif clan_tag is not pos is None:
                if clan_tag.isdigit():
                    pos = int(clan_tag)
                    if pos == 0:
                        e = discord.Embed(
                            description=f"Positions start from 1 not from 0. Run `{ctx.prefix}help db` for more help.")
                        await ctx.send(embed=e)
                        return
                    query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                    if not query:
                        embed = discord.Embed(title="Error",
                                              description=f"No Clan is Linked for your profile. To link one please do `{ctx.prefix}add clan/c #clantag`.` "
                                                          f"To look for an individual clan please run `{ctx.prefix}attacks #clantag`",
                                              colour=ctx.red)
                        await ctx.send(embed=embed)
                        return
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=ctx.green
                    )
                    msg = await ctx.send(embed=embed)
                    try:
                        db_tag = [n[0] for n in query]
                        clan = db_tag[pos - 1]
                    except IndexError:
                        e = discord.Embed(
                            description=f"No Clan is linked at {pos}th position for your Profile. Run `{ctx.prefix}userinfo/ui` to check the list of linked clans"
                                        f"To link a new base use `{ctx.prefix}add clan/c #clantag`")
                        await msg.edit(embed=e)
                        return
                    try:
                        war = await self.bot.coc.get_current_war(clan)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                    message = await war_attack(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=message)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return
                elif clan_tag[0] == '-':
                    e = discord.Embed(
                        description=f"I don't take negative input. Run `{ctx.prefix}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                else:
                    embed = discord.Embed(
                        description="Fetching Data <a:loading:784651381419409408>",
                        colour=ctx.green
                    )
                    msg = await ctx.send(embed=embed)
                    clan_tag = coc.utils.correct_tag(clan_tag)
                    if not utils.is_valid_tag(clan_tag):
                        embed = discord.Embed(title="Error",
                                              description="You didn't give me a proper tag! Please check your tag!",
                                              colour=ctx.red)
                        await ctx.send(embed=embed)
                        return

                    try:
                        war = await self.bot.coc.get_current_war(clan_tag)
                    except (coc.PrivateWarLog, coc.NotFound) as error:
                        if error.__class__.__name__ == 'PrivateWarLog':
                            embed = discord.Embed(title="Error",
                                                  description="Private War Log!!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                        else:
                            embed = discord.Embed(title="Error",
                                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                                  colour=ctx.red)
                            await msg.edit(embed=embed)
                            return
                    message = await war_attack(war)
                    await asyncio.sleep(0.3)
                    try:
                        await msg.edit(embed=message)
                        return
                    except discord.errors.HTTPException:
                        await msg.edit(embed=discord.Embed(
                            description="Clan isn't in war? or war just Ended/Declared recently? Give API sometime to update the data."))
                    return

    @staticmethod
    async def war_attack_say(ctx, war):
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
    async def attacks(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id = $1", ctx.author.id)
            if not query:
                return await self.account_error(ctx)
            else:
                clan_tag = [n[0] for n in query][0]
            try:
                war = await self.bot.coc.get_current_war(clan_tag)
            except coc.NotFound:
                return await self.not_found_error(ctx)
            except coc.PrivateWarLog:
                embed = discord.Embed(title="Error",
                                      description="Private War Log!!",
                                      colour=ctx.red)
                return await ctx.send(embed=embed)
            await self.war_attack_say(ctx, war)
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    return await self.zero_position_error(ctx)
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    return await self.account_error(ctx)
                try:
                    clan_tag = [n[0] for n in query][pos - 1]
                except IndexError:
                    return self.position_error(ctx, pos)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    return await self.not_found_error(ctx)
                except coc.PrivateWarLog:
                    embed = discord.Embed(title="Error",
                                          description="Private War Log!!",
                                          colour=ctx.red)
                    return await ctx.send(embed=embed)
                await self.war_attack_say(ctx, war)
            elif clan_tag[0] == '-':
                return self.negative_error(ctx)
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    return await self.proper_tag_error(ctx)
                try:
                    war = await self.bot.coc.get_current_war(clan_tag)
                except coc.NotFound:
                    return await self.not_found_error(ctx)
                except coc.PrivateWarLog:
                    embed = discord.Embed(title="Error",
                                          description="Private War Log!!",
                                          colour=ctx.red)
                    return await ctx.send(embed=embed)
                await self.war_attack_say(ctx, war)

    @attacks.before_invoke
    async def attacks_invoke(self, ctx):
        await ctx.trigger_typing()


def setup(bot):
    bot.add_cog(War(bot))
