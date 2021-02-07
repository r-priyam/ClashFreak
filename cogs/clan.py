import coc
import discord
import asyncio
from discord.ext import commands
from coc import utils
from cogs.utils.colours import clan_embed_colour
from cogs.utils.clan_helper import clan_composition, players_command, heroes_command, donation_command, donation_ascending, donation_descending, clan_command

error_colour = 0xb61717
fetch_data = 0xff3333


class Clan(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="clan")
    @commands.cooldown(2, 5, commands.BucketType.user)
    async def clan(self, ctx):
        if ctx.invoked_subcommand is None:
            e = discord.Embed(title=f"Commands Available for {self.bot.prefixes.get(ctx.guild.id, '+')}clan are -\n",
                              description=f"**Type**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan info/i #CLANTAG           `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan badge/b #CLANTAG          `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan compo/co #CLANTAG         `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan heroes/h #CLANTAG         `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan players/p #CLANTAG        `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan donation/d #CLANTAG       `\n\n"
                                          
                                          f"**Example**\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan info/i #ABC               `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan badge/b #ABC              `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan compo/co #ABC             `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan heroes/h #ABC             `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan players/p #ABC            `\n"
                                          f"• `{self.bot.prefixes.get(ctx.guild.id, '+')}clan donation/d #ABC           `\n\n"
                                          f"Please run **{self.bot.prefixes.get(ctx.guild.id, '+')}help clan** for more help.\n"
                                          f"**If you have linked any account to __Bot__ then you can\nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}clan command 1 or 2`**\n"
                                          f"Please run **`{self.bot.prefixes.get(ctx.guild.id, '+')}help db`** for further help.",
                              color=0x00afff)
            await ctx.send(embed=e)

    @clan.command(aliases=["co"])
    async def compo(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan compo/co #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            clan = await self.bot.coc.get_clan(clan_tag)
            a = await clan_composition(clan)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a)
            return
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan compo/co #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    clan = db_tag[pos-1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan = await self.bot.coc.get_clan(clan)
                a = await clan_composition(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)
                return
            elif clan_tag[0] == '-':
                e = discord.Embed(description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return

                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                m = await ctx.send(embed=embed)
                a = await clan_composition(clan)
                await asyncio.sleep(0.5)
                await m.edit(embed=a)
                return

    @clan.command(aliases=['i'])
    async def info(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan info/i #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            clan = await self.bot.coc.get_clan(clan_tag)
            a = await clan_command(clan)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a)
            return
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan info/i #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    clan = db_tag[pos-1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan = await self.bot.coc.get_clan(clan)
                a = await clan_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a)
                return
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                await ctx.send(embed=e)
                return

            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return

                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                m = await ctx.send(embed=embed)
                a = await clan_command(clan)
                await asyncio.sleep(0.5)
                await m.edit(embed=a)

    @clan.command(aliases=['p'])
    async def players(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan players/p #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            clan = await self.bot.coc.get_clan(clan_tag)
            embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>", colour=0x2fa5c6)
            msg = await ctx.send(embed=embed)
            a = await players_command(clan)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a[0])
            if clan.member_count <= 25:
                return
            else:
                await msg.add_reaction("◀️")
                await msg.add_reaction("▶️")
            while True:
                try:
                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r, u: r.message.id == msg.id and str(
                        r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                    if str(reaction) == "◀️":
                        await asyncio.sleep(0.5)
                        await msg.edit(embed=a[0])
                        await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "▶️":
                        if clan.member_count <= 25:
                            await msg.remove_reaction(reaction, user)
                        else:
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=a[1])
                            await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "<:10:768856818361171968>":
                        break
                except asyncio.TimeoutError:
                    await msg.clear_reactions()
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    await ctx.send("Positions are from 1 not from 0")
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan players/p #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    clan = db_tag[pos-1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                clan = await self.bot.coc.get_clan(clan)
                embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>",
                                      colour=0x2fa5c6)
                msg = await ctx.send(embed=embed)
                a = await players_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    return
                else:
                    await msg.add_reaction("◀️")
                    await msg.add_reaction("▶️")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            if clan.member_count <= 25:
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:10:768856818361171968>":
                            break
                    except asyncio.TimeoutError:
                        await msg.clear_reactions()
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>", colour=0x2fa5c6)
                msg = await ctx.send(embed=embed)
                a = await players_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    return
                else:
                    await msg.add_reaction("◀️")
                    await msg.add_reaction("▶️")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            if clan.member_count <= 25:
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:10:768856818361171968>":
                            break
                    except asyncio.TimeoutError:
                        await msg.clear_reactions()

    @clan.command(aliases=['d'])
    async def donation(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run {self.bot.prefixes.get(ctx.guild.id, '+')}clan donation/d #clantag",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            clan = await self.bot.coc.get_clan(clan_tag)
            embed = discord.Embed(
                description="Fetching Data <a:loading:784651381419409408>",
                colour=fetch_data
            )
            msg = await ctx.send(embed=embed)
            a = await donation_command(clan)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a[0])
            if clan.member_count <= 25:
                await msg.add_reaction("🔻")
                await msg.add_reaction("🔼")
            else:
                for emoji in ("◀️", "▶️", "🔻", "🔼"):
                    await msg.add_reaction(emoji)
            while True:
                try:
                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                          u: r.message.id == msg.id and str(
                        r) in ["🔻", "🔼", "◀️", "▶️"] and u == ctx.author, timeout=60.0)
                    if str(reaction) == "◀️":
                        await msg.edit(embed=a[0])
                        await asyncio.sleep(0.5)
                        await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "▶️":
                        if clan.member_count <= 25:
                            await asyncio.sleep(0.5)
                            await msg.remove_reaction(reaction, user)
                        else:
                            await msg.edit(embed=a[1])
                            await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "🔻":
                        await msg.clear_reactions()
                        b = await donation_ascending(clan)
                        await msg.edit(embed=b[0])
                        if clan.member_count <= 25:
                            return
                        else:
                            for emoji in ("◀️", "▶️", "🔼"):
                                await asyncio.sleep(0.5)
                                await msg.add_reaction(emoji)
                        while True:
                            try:
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                    r) in ["▶️", "◀️", "🔼"] and u == ctx.author, timeout=60.0)
                                if str(reaction) == "◀️":
                                    await asyncio.sleep(0.5)
                                    await msg.edit(embed=b[0])
                                    await msg.remove_reaction(reaction, user)
                                elif str(reaction) == "▶️":
                                    await asyncio.sleep(0.5)
                                    if clan.member_count <= 25:
                                        await msg.remove_reaction(reaction, user)
                                    else:
                                        await msg.edit(embed=b[1])
                                        await asyncio.sleep(0.5)
                                        await msg.remove_reaction(reaction, user)
                                elif str(reaction) == "🔼":
                                    await asyncio.sleep(0.5)
                                    await msg.clear_reactions()
                                    c = await donation_descending(clan)
                                    await msg.edit(embed=c[0])
                                    if clan.member_count <= 25:
                                        return
                                    else:
                                        for emoji in ("◀️", "▶️"):
                                            await asyncio.sleep(0.5)
                                            await msg.add_reaction(emoji)
                                    while True:
                                        try:
                                            reaction, user = await self.bot.wait_for("reaction_add",
                                                                                     check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                                                                         r) in ["▶️", "◀️",
                                                                                                       "🔻"] and u == ctx.author,
                                                                                     timeout=60.0)
                                            if str(reaction) == "◀️":
                                                await asyncio.sleep(0.5)
                                                await msg.edit(embed=c[0])
                                                await msg.remove_reaction(reaction, user)
                                            elif str(reaction) == "▶️":
                                                await asyncio.sleep(0.5)
                                                if clan.member_count <= 25:
                                                    await msg.remove_reaction(reaction, user)
                                                else:
                                                    await msg.edit(embed=c[1])
                                                    await msg.remove_reaction(reaction, user)
                                            elif str(reaction) == "<:10:768856818361171968>":
                                                break
                                        except asyncio.TimeoutError:
                                            await msg.clear_reactions()
                                            return
                                elif str(reaction) == "<:10:768856818361171968>":
                                    break
                            except asyncio.TimeoutError:
                                await msg.clear_reactions()
                                return
                    elif str(reaction) == "🔼":
                        await msg.clear_reactions()
                        c = await donation_descending(clan)
                        await asyncio.sleep(0.5)
                        await msg.edit(embed=c[0])
                        if clan.member_count <= 25:
                            return
                        else:
                            for emoji in ("◀️", "▶️", "🔻"):
                                await msg.add_reaction(emoji)
                        while True:
                            try:
                                reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                    r) in ["▶️", "◀️", "🔻"] and u == ctx.author, timeout=60.0)
                                if str(reaction) == "◀️":
                                    await msg.edit(embed=c[0])
                                    await msg.remove_reaction(reaction, user)
                                elif str(reaction) == "▶️":
                                    if clan.member_count <= 25:
                                        await msg.remove_reaction(reaction, user)
                                    else:
                                        await msg.edit(embed=c[1])
                                        await msg.remove_reaction(reaction, user)
                                elif str(reaction) == "🔻":
                                    await msg.clear_reactions()
                                    b = await donation_ascending(clan)
                                    await msg.edit(embed=b[0])
                                    if clan.member_count <= 25:
                                        return
                                    else:
                                        for emoji in ("◀️", "▶️"):
                                            await msg.add_reaction(emoji)
                                    while True:
                                        try:
                                            reaction, user = await self.bot.wait_for("reaction_add",
                                                                                     check=lambda r,
                                                                                                  u: r.message.id == msg.id and str(
                                                                                         r) in ["▶️", "◀️",
                                                                                                       "🔼"] and u == ctx.author,
                                                                                     timeout=60.0)
                                            if str(reaction) == "◀️":
                                                await msg.edit(embed=b[0])
                                                await msg.remove_reaction(reaction, user)
                                            elif str(reaction) == "▶️":
                                                if clan.member_count <= 25:
                                                    await msg.remove_reaction(reaction, user)
                                                else:
                                                    await msg.edit(embed=b[1])
                                                    await msg.remove_reaction(reaction, user)
                                            elif str(reaction) == "<:10:768856818361171968>":
                                                break
                                        except asyncio.TimeoutError:
                                            await msg.clear_reactions()
                                            return
                                elif str(reaction) == "<:10:768856818361171968>":
                                    break
                            except asyncio.TimeoutError:
                                await msg.clear_reactions()
                                return

                except asyncio.TimeoutError:
                    await msg.clear_reactions()
                    return
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan donation/d #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    clan = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                clan = await self.bot.coc.get_clan(clan)
                a = await donation_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    await msg.add_reaction("🔻")
                    await msg.add_reaction("🔼")
                else:
                    for emoji in ("◀️", "▶️", "🔻", "🔼"):
                        await asyncio.sleep(0.5)
                        await msg.add_reaction(emoji)
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["🔻", "🔼", "◀️", "▶️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            await asyncio.sleep(0.5)
                            if clan.member_count <= 25:
                                await asyncio.sleep(0.5)
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "🔻":
                            await asyncio.sleep(0.5)
                            await msg.clear_reactions()
                            b = await donation_ascending(clan)
                            await msg.edit(embed=b[0])
                            if clan.member_count <= 25:
                                return
                            else:
                                for emoji in ("◀️", "▶️", "🔼"):
                                    await asyncio.sleep(0.5)
                                    await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                          u: r.message.id == msg.id and str(
                                        r) in ["▶️", "◀️", "🔼"] and u == ctx.author, timeout=60.0)
                                    if str(reaction) == "◀️":
                                        await asyncio.sleep(0.5)
                                        await msg.edit(embed=b[0])
                                        await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "▶️":
                                        if clan.member_count <= 25:
                                            await asyncio.sleep(0.5)
                                            await msg.remove_reaction(reaction, user)
                                        else:
                                            await asyncio.sleep(0.5)
                                            await msg.edit(embed=b[1])
                                            await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "🔼":
                                        await asyncio.sleep(0.5)
                                        await msg.clear_reactions()
                                        c = await donation_descending(clan)
                                        await msg.edit(embed=c[0])
                                        if clan.member_count <= 25:
                                            return
                                        else:
                                            for emoji in ("◀️", "▶️"):
                                                await msg.add_reaction(emoji)
                                        while True:
                                            try:
                                                reaction, user = await self.bot.wait_for("reaction_add",
                                                                                         check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                                                                             r) in ["▶️", "◀️",
                                                                                                           "🔻"] and u == ctx.author,
                                                                                         timeout=60.0)
                                                if str(reaction) == "◀️":
                                                    await msg.edit(embed=c[0])
                                                    await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "▶️":
                                                    if clan.member_count <= 25:
                                                        await msg.remove_reaction(reaction, user)
                                                    else:
                                                        await msg.edit(embed=c[1])
                                                        await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "<:10:768856818361171968>":
                                                    break
                                            except asyncio.TimeoutError:
                                                await msg.clear_reactions()
                                                return
                                    elif str(reaction) == "<:10:768856818361171968>":
                                        break
                                except asyncio.TimeoutError:
                                    await msg.clear_reactions()
                                    return
                        elif str(reaction) == "🔼":
                            await msg.clear_reactions()
                            c = await donation_descending(clan)
                            await msg.edit(embed=c[0])
                            if clan.member_count <= 25:
                                return
                            else:
                                for emoji in ("◀️", "▶️", "🔻"):
                                    await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                          u: r.message.id == msg.id and str(
                                        r) in ["▶️", "◀️", "🔻"] and u == ctx.author, timeout=60.0)
                                    if str(reaction) == "◀️":
                                        await msg.edit(embed=c[0])
                                        await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "▶️":
                                        if clan.member_count <= 25:
                                            await msg.remove_reaction(reaction, user)
                                        else:
                                            await msg.edit(embed=c[1])
                                            await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "🔻":
                                        await msg.clear_reactions()
                                        b = await donation_ascending(clan)
                                        await msg.edit(embed=b[0])
                                        if clan.member_count <= 25:
                                            return
                                        else:
                                            for emoji in ("◀️", "▶️"):
                                                await msg.add_reaction(emoji)
                                        while True:
                                            try:
                                                reaction, user = await self.bot.wait_for("reaction_add",
                                                                                         check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                                                                             r) in ["▶️", "◀️",
                                                                                                           "🔼"] and u == ctx.author,
                                                                                         timeout=60.0)
                                                if str(reaction) == "◀️":
                                                    await msg.edit(embed=b[0])
                                                    await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "▶️":
                                                    if clan.member_count <= 25:
                                                        await msg.remove_reaction(reaction, user)
                                                    else:
                                                        await msg.edit(embed=b[1])
                                                        await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "<:10:768856818361171968>":
                                                    break
                                            except asyncio.TimeoutError:
                                                await msg.clear_reactions()
                                                return
                                    elif str(reaction) == "<:10:768856818361171968>":
                                        break
                                except asyncio.TimeoutError:
                                    await msg.clear_reactions()
                                    return

                    except asyncio.TimeoutError:
                        await msg.clear_reactions()
                        return
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(
                    description="Fetching Data <a:loading:784651381419409408>",
                    colour=fetch_data
                )
                msg = await ctx.send(embed=embed)
                a = await donation_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    await msg.add_reaction("🔻")
                    await msg.add_reaction("🔼")
                else:
                    for emoji in ("◀️", "▶️", "🔻", "🔼"):
                        await asyncio.sleep(0.5)
                        await msg.add_reaction(emoji)
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["🔻", "🔼", "◀️", "▶️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await asyncio.sleep(0.5)
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            await asyncio.sleep(0.5)
                            if clan.member_count <= 25:
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "🔻":
                            await asyncio.sleep(0.5)
                            await msg.clear_reactions()
                            b = await donation_ascending(clan)
                            await msg.edit(embed=b[0])
                            if clan.member_count <= 25:
                                return
                            else:
                                for emoji in ("◀️", "▶️", "🔼"):
                                    await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                          u: r.message.id == msg.id and str(
                                        r) in ["▶️", "◀️", "🔼"] and u == ctx.author, timeout=60.0)
                                    if str(reaction) == "◀️":
                                        await asyncio.sleep(0.5)
                                        await msg.edit(embed=b[0])
                                        await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "▶️":
                                        await asyncio.sleep(0.5)
                                        if clan.member_count <= 25:
                                            await msg.remove_reaction(reaction, user)
                                        else:
                                            await msg.edit(embed=b[1])
                                            await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "🔼":
                                        await asyncio.sleep(0.5)
                                        await msg.clear_reactions()
                                        c = await donation_descending(clan)
                                        await msg.edit(embed=c[0])
                                        if clan.member_count <= 25:
                                            return
                                        else:
                                            for emoji in ("◀️", "▶️"):
                                                await asyncio.sleep(0.5)
                                                await msg.add_reaction(emoji)
                                        while True:
                                            try:
                                                reaction, user = await self.bot.wait_for("reaction_add",
                                                                                         check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                                                                             r) in ["▶️", "◀️",
                                                                                                           "🔻"] and u == ctx.author,
                                                                                         timeout=60.0)
                                                if str(reaction) == "◀️":
                                                    await asyncio.sleep(0.5)
                                                    await msg.edit(embed=c[0])
                                                    await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "▶️":
                                                    await asyncio.sleep(0.5)
                                                    if clan.member_count <= 25:
                                                        await msg.remove_reaction(reaction, user)
                                                    else:
                                                        await msg.edit(embed=c[1])
                                                        await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "<:10:768856818361171968>":
                                                    break
                                            except asyncio.TimeoutError:
                                                await asyncio.sleep(0.5)
                                                await msg.clear_reactions()
                                                return
                                    elif str(reaction) == "<:10:768856818361171968>":
                                        break
                                except asyncio.TimeoutError:
                                    await asyncio.sleep(0.5)
                                    await msg.clear_reactions()
                                    return
                        elif str(reaction) == "🔼":
                            await asyncio.sleep(0.5)
                            await msg.clear_reactions()
                            c = await donation_descending(clan)
                            await msg.edit(embed=c[0])
                            if clan.member_count <= 25:
                                return
                            else:
                                for emoji in ("◀️", "▶️", "🔻"):
                                    await msg.add_reaction(emoji)
                            while True:
                                try:
                                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                                          u: r.message.id == msg.id and str(
                                        r) in ["▶️", "◀️", "🔻"] and u == ctx.author, timeout=60.0)
                                    if str(reaction) == "◀️":
                                        await asyncio.sleep(0.5)
                                        await msg.edit(embed=c[0])
                                        await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "▶️":
                                        await asyncio.sleep(0.5)
                                        if clan.member_count <= 25:
                                            await msg.remove_reaction(reaction, user)
                                        else:
                                            await msg.edit(embed=c[1])
                                            await msg.remove_reaction(reaction, user)
                                    elif str(reaction) == "🔻":
                                        await asyncio.sleep(0.5)
                                        await msg.clear_reactions()
                                        b = await donation_ascending(clan)
                                        await msg.edit(embed=b[0])
                                        if clan.member_count <= 25:
                                            return
                                        else:
                                            for emoji in ("◀️", "▶️"):
                                                await msg.add_reaction(emoji)
                                        while True:
                                            try:
                                                reaction, user = await self.bot.wait_for("reaction_add",
                                                                                         check=lambda r,
                                                                                                      u: r.message.id == msg.id and str(
                                                                                             r) in ["▶️", "◀️",
                                                                                                           "🔼"] and u == ctx.author,
                                                                                         timeout=60.0)
                                                if str(reaction) == "◀️":
                                                    await asyncio.sleep(0.5)
                                                    await msg.edit(embed=b[0])
                                                    await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "▶️":
                                                    await asyncio.sleep(0.5)
                                                    if clan.member_count <= 25:
                                                        await msg.remove_reaction(reaction, user)
                                                    else:
                                                        await msg.edit(embed=b[1])
                                                        await msg.remove_reaction(reaction, user)
                                                elif str(reaction) == "<:10:768856818361171968>":
                                                    break
                                            except asyncio.TimeoutError:
                                                await asyncio.sleep(0.5)
                                                await msg.clear_reactions()
                                                return
                                    elif str(reaction) == "<:10:768856818361171968>":
                                        break
                                except asyncio.TimeoutError:
                                    await asyncio.sleep(0.5)
                                    await msg.clear_reactions()
                                    return

                    except asyncio.TimeoutError:
                        await msg.clear_reactions()
                        return

    @clan.command(aliases=['h'])
    async def heroes(self, ctx, clan_tag=None, pos=None):
        if clan_tag is pos is None:
            query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
            if not query:
                embed = discord.Embed(title="Error",
                                      description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                  f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan heroes/h #clantag`",
                                      colour=error_colour)
                await ctx.send(embed=embed)
                return
            else:
                db_tag = [n[0] for n in query]
                clan_tag = db_tag[0]
            clan = await self.bot.coc.get_clan(clan_tag)
            embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>", colour=0x2fa5c6)
            msg = await ctx.send(embed=embed)
            a = await heroes_command(clan)
            await asyncio.sleep(0.5)
            await msg.edit(embed=a[0])
            if clan.member_count <= 25:
                return
            else:
                await msg.add_reaction("◀️")
                await msg.add_reaction("▶️")
            while True:
                try:
                    reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                          u: r.message.id == msg.id and str(
                        r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                    if str(reaction) == "◀️":
                        await msg.edit(embed=a[0])
                        await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "▶️":
                        if clan.member_count <= 25:
                            await msg.remove_reaction(reaction, user)
                        else:
                            await msg.edit(embed=a[1])
                            await msg.remove_reaction(reaction, user)
                    elif str(reaction) == "<:10:768856818361171968>":
                        break
                except asyncio.TimeoutError:
                    await msg.clear_reactions()
        elif clan_tag is not pos is None:
            if clan_tag.isdigit():
                pos = int(clan_tag)
                if pos == 0:
                    e = discord.Embed(
                        description=f"Positions start from 1 not from 0. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                    await ctx.send(embed=e)
                    return
                query = await self.bot.db.fetch("SELECT tag FROM clans WHERE user_id=$1", ctx.author.id)
                if not query:
                    embed = discord.Embed(title="Error",
                                          description=f"No Clan is Linked for your profile. To link one please do `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag` "
                                                      f"To look for an individual clan please run `{self.bot.prefixes.get(ctx.guild.id, '+')}clan heroes/h #clantag`",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                try:
                    db_tag = [n[0] for n in query]
                    clan = db_tag[pos - 1]
                except IndexError:
                    e = discord.Embed(
                        description=f"No Clan is linked at {pos}th position for your Profile. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo/ui` to check the list of linked clans"
                                    f"To link a new base use `{self.bot.prefixes.get(ctx.guild.id, '+')}add clan/c #clantag`")
                    await ctx.send(embed=e)
                    return
                clan = await self.bot.coc.get_clan(clan)
                embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>",
                                      colour=0x2fa5c6)
                msg = await ctx.send(embed=embed)
                a = await heroes_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    return
                else:
                    await msg.add_reaction("◀️")
                    await msg.add_reaction("▶️")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            if clan.member_count <= 25:
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:10:768856818361171968>":
                            break
                    except asyncio.TimeoutError:
                        await msg.clear_reactions()
                        return
            elif clan_tag[0] == '-':
                e = discord.Embed(
                    description=f"I don't take negative input. Run `{self.bot.prefixes.get(ctx.guild.id, '+')}help db` for more help.")
                await ctx.send(embed=e)
                return
            else:
                clan_tag = coc.utils.correct_tag(clan_tag)
                if not utils.is_valid_tag(clan_tag):
                    embed = discord.Embed(title="Error",
                                          description="You didn't give me a proper tag! Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return

                try:
                    clan = await self.bot.coc.get_clan(clan_tag)
                except coc.NotFound:
                    embed = discord.Embed(title="Error",
                                          description="Clan for provided tag doesn't exist. Please check your tag!",
                                          colour=error_colour)
                    await ctx.send(embed=embed)
                    return
                embed = discord.Embed(description=f"Loading Data <a:717121066358800414:776463360090701884>", colour=0x2fa5c6)
                msg = await ctx.send(embed=embed)
                a = await heroes_command(clan)
                await asyncio.sleep(0.5)
                await msg.edit(embed=a[0])
                if clan.member_count <= 25:
                    return
                else:
                    await msg.add_reaction("◀️")
                    await msg.add_reaction("▶️")
                while True:
                    try:
                        reaction, user = await self.bot.wait_for("reaction_add", check=lambda r,
                                                                                              u: r.message.id == msg.id and str(
                            r) in ["▶️", "◀️"] and u == ctx.author, timeout=60.0)
                        if str(reaction) == "◀️":
                            await msg.edit(embed=a[0])
                            await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "▶️":
                            if clan.member_count <= 25:
                                await msg.remove_reaction(reaction, user)
                            else:
                                await msg.edit(embed=a[1])
                                await msg.remove_reaction(reaction, user)
                        elif str(reaction) == "<:10:768856818361171968>":
                            break
                    except asyncio.TimeoutError:
                        await msg.clear_reactions()

    @clan.command(aliases=['b'])
    async def badge(self, ctx, clan_tag):
        clan_tag = coc.utils.correct_tag(clan_tag)
        if not utils.is_valid_tag(clan_tag):
            embed = discord.Embed(title="Error",
                                  description="You didn't give me a proper tag! Please check your tag!",
                                  colour=error_colour)
            await ctx.send(embed=embed)
            return

        try:
            clan = await self.bot.coc.get_clan(clan_tag)
        except coc.NotFound:
            embed = discord.Embed(title="Error",
                                  description="Clan for provided tag doesn't exist. Please check your tag!",
                                  colour=error_colour)
            await ctx.send(embed=embed)
            return
        color = await clan_embed_colour(clan.level)
        embed = discord.Embed(title=f"{clan.name} - {clan.tag}", color=color)
        embed.set_image(url=clan.badge.url)
        await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(Clan(bot))
