import asyncio
from datetime import datetime

import discord
from discord.ext import commands

from cogs.utils import checks

help_message = """**[Setup](https://www.clashfreak.games/commands#setup)** : `+help setup`\n
**[Clan/Player Activity](https://www.clashfreak.games/commands#activity)** : `+help activity`\n
**[Profile](https://www.clashfreak.games/commands#profile)** : `+help profile`\n
**[Player](https://www.clashfreak.games/commands#player)** : `+help player`\n
**[Clan](https://www.clashfreak.games/commands#clan)** : `+help clan`\n
**[War](https://www.clashfreak.games/commands#war)** : `+help war`\n
**[Clan War League](https://www.clashfreak.games/commands#cwl)** : `+help cwl`\n
**[Tournament](https://www.clashfreak.games/commands#tournament)** : `+help tournament`\n
**[Config](https://www.clashfreak.games/commands#config)** : `+help config`\n
**[Misc](https://www.clashfreak.games/commands#misc)** : `+help misc`\n
**[Support Server](https://discord.gg/VmK3hQmysq)** | **[Support Bot Development](https://www.patreon.com/clashfreak)**
"""


# noinspection PyBroadException
class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.support = "https://discord.gg/VmK3hQmysq"
        self.help_colour = 0x1faaea
        self.commands_link = 'https://www.clashfreak.games/commands'

    @commands.group(invoke_without_command=True)
    async def help(self, ctx):
        if ctx.invoked_subcommand is None and ctx.message.content == f"{ctx.prefix}help":
            e = discord.Embed(description=help_message, colour=self.help_colour)
            e.set_author(name='Clash Freak Help Commands', url='https://www.clashfreak.games',
                         icon_url=self.bot.user.avatar_url)
            e.set_thumbnail(url=self.bot.user.avatar_url)
            e.set_footer(text=f"Use {ctx.prefix}help command for more info on a category or click on the URL.")
            await ctx.send(embed=e)
        else:
            await ctx.send(embed=discord.Embed(
                description=f"<:red:770283275246632981> Couldn't Find Anything.\nCommands Documentation : "
                            f"[Click Here](https://www.clashfreak.games/commands)\nHelp commands : `{ctx.prefix}help`\n"
                            f"Need more help? [Join support server]({self.support})",
                colour=ctx.red))

    @help.command()
    @checks.bot_required_perms()
    async def setup(self, ctx):
        e = discord.Embed(title="Start Commands", colour=self.help_colour, timestamp=datetime.utcnow())
        e.description = f"Documentation Link : [Click Here](https://www.clashfreak.games/commands#stop)\n\n" \
                        f"**`{ctx.prefix}start embed ClanTag`**\nStarts the auto-updating clan promotional embed " \
                        f"message in channel\n\n" \
                        f"**`{ctx.prefix}start clanlog ClanTag`**\nStarts the clan members-log in respective " \
                        f"channel\n\n" \
                        f"**`{ctx.prefix}start cgboard ClanTag`**\nStarts the clan games points board\n\n" \
                        f"**`{ctx.prefix}start warfeed ClanTag`**\nStarts the clan war feed for a clan in channel\n\n" \
                        f"**`{ctx.prefix}start donation ClanTag`**\nStarts the donations feed for a clan in " \
                        f"channel\n\n" \
                        f"**`{ctx.prefix}start boost ClanTag`**\nStarts the Super Troops Board for a clan in " \
                        f"channel\n\n" \
                        f"**`{ctx.prefix}start lastonline ClanTag`**\nStarts the last online board for a clan in " \
                        f"channel\n\n" \
                        f"**`{ctx.prefix}start donationboard ClanTag`**\nStarts the clan donation board in " \
                        f"respective channel"
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        message = await ctx.send(embed=e)
        reactions = ["<:backward:830474679411933216>", "<:forward:830474647463002162>", "<:plus:830474007857332275>"]
        for reaction in reactions:
            await message.add_reaction(reaction)
        while True:
            embed = discord.Embed(title="Stop Commands",
                                  description=f"Documentation Link : [Click Here]({self.commands_link}#start)\n\n"
                                              f"**`{ctx.prefix}stop embed ClanTag`**\nStops clan embed message in a "
                                              f"channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop clanlog ClanTag`**\nStops clan member log in a "
                                              f"channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop cgboard ClanTag`**\nStops clan games points board "
                                              f"in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop warfeed ClanTag`**\nStops clan war feed in a "
                                              f"channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop donation ClanTag`**\nStops donation feed in a "
                                              f"channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop boost ClanTag`**\nStops the Super Troops Board in "
                                              f"channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop lastonline ClanTag`**\nStops the last online board "
                                              f"in a channel\n\n"
                                              f"**`{ctx.prefix}stop donationboard ClanTag`**\nStops clan donation board"
                                              f" in a channel if enabled",
                                  colour=self.help_colour, timestamp=datetime.utcnow())
            embed.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
            try:
                reaction, user = await self.bot.wait_for("reaction_add",
                                                         check=lambda r, u: r.message.id == message.id and str(
                                                             r) in reactions and u == ctx.author, timeout=500.0)
                if str(reaction) == reactions[0]:
                    await message.edit(embed=e)
                    await message.remove_reaction(reaction, user)
                elif str(reaction) == reactions[1]:
                    await message.edit(embed=embed)
                    await message.remove_reaction(reaction, user)
                elif str(reaction) == reactions[2]:
                    await message.clear_reactions()
                    await message.edit(embed=e)
                    await ctx.send(embed=embed)
                    break
            except asyncio.TimeoutError:
                try:
                    await message.clear_reactions()
                except:
                    pass
                finally:
                    break

    @help.command()
    async def cwl(self, ctx):
        e = discord.Embed(title="Clan War League Commands", colour=self.help_colour, timestamp=datetime.utcnow())
        e.description = f"Documentation Link : [Click Here](https://www.clashfreak.games/commands#cwl)\n\n" \
                        f"**`{ctx.prefix}cwl war ClanTag`**\nGet info for current cwl war\n\n" \
                        f"**`{ctx.prefix}cwl squad ClanTag`**\nGet a list of all players in CWL\n\n" \
                        f"**`{ctx.prefix}cwl ranks ClanTag`**\nGet a clans leaderboard in CWL\n\n" \
                        f"**`{ctx.prefix}cwl stars ClanTag`**\nGet a list of total stars of players in CWL\n\n" \
                        f"**`{ctx.prefix}cwl roster ClanTag`**\nGet a list of all clans composition in CWL\n\n" \
                        f"**`{ctx.prefix}cwl rounds ClanTag`**\nGet war info for the available rounds in CWL\n\n" \
                        f"**`{ctx.prefix}cwl players ClanTag`**\nGet a list of Players in war for clan and " \
                        "opponent\n\n" \
                        f"**`{ctx.prefix}cwl export ClanTag`**\nExport Current CWL data into Excel sheet\n\n" \
                        f"**`{ctx.prefix}cwl attacks ClanTag`**\nGet a list of attacks for the available rounds " \
                        "in CWL\n\n" \
                        f"`ClanTag` is optional if you have linked a clan with bot. " \
                        f"Run `{ctx.prefix}help profile` for more info."
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def tournament(self, ctx):
        e = discord.Embed(title="Tournament Commands", colour=self.help_colour, timestamp=datetime.utcnow())
        e.description = f"Documentation Link : [Click Here](https://www.clashfreak.games/commands#tournament)\n\n" \
                        f"**`{ctx.prefix}tournament create Tournament Name`**\nCreate a Tournament\n\n" \
                        f"**`{ctx.prefix}tournament cancel Tournament ID`**\nStop ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament register ID PlayerTag`**\nRegister for ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament unregister ID PlayerTag`**\nUnResister for ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament info ID`**\nGet Tournament info for the provided ID\n\n" \
                        f"**`{ctx.prefix}tournament applications ID`**\nGet a list of Players registered for the " \
                        f"Tournament\n\n" \
                        f"**`{ctx.prefix}tournament stats`**\nGet info about all the Tournaments in a Server\n\n" \
                        f"**`{ctx.prefix}tournament active`**\nGet a list of all the Active Tournaments in a Server"
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def profile(self, ctx):
        e = discord.Embed(title="Profile Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#profile)\n\n"
                                      f"**`{ctx.prefix}add base PlayerTag`**\nLinks an account to user\n\n"
                                      f"**`{ctx.prefix}add clan ClanTag`**\nLinks a clan to user\n\n"
                                      f"**`{ctx.prefix}remove base PlayerTag`**\nRemoves linked account from user\n\n"
                                      f"**`{ctx.prefix}remove clan ClanTag`**\nRemoves linked clan from user\n\n"
                                      f"**`{ctx.prefix}forcelink base User PlayerTag`**\nForce links an account to "
                                      f"user.\n\n"
                                      f"**`{ctx.prefix}forcelink User ClanTag`**\nForce links a clan to user.\n\n"
                                      f"**`{ctx.prefix}forceremove base User PlayerTag`**\nForce removes an account "
                                      f"from the user.\n\n"
                                      f"**`{ctx.prefix}forceremove clan User ClanTag`**\nForce removes a clan from "
                                      f"the user.\n\n"
                                      f"**`{ctx.prefix}userinfo (optional member)`**\nGives a list of bases/clans "
                                      f"linked with user\n\n",
                          color=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def activity(self, ctx):
        e = discord.Embed(title="Clan/Player Activity Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#activity)\n\n"
                                      f"**In order to get the activity data your Clan Last Online Board should be "
                                      f"enabled. {ctx.prefix}help setup for more info.**\n\n"
                                      f"**`{ctx.prefix}activity bar ClanTag`**\nGet average activity recorded data "
                                      f"for a clan in Bar graph format\n\n"
                                      f"**`{ctx.prefix}activity bar PlayerTag`**\nGet average activity recorded data "
                                      f"for a player in Bar graph format\n\n"
                                      f"**`{ctx.prefix}activity line ClanTag`**\nGet average activity recorded data "
                                      f"for a clan in Line graph format\n\n"
                                      f"**`{ctx.prefix}activity line PlayerTag`**\nGet average activity recorded data "
                                      f"for a player in Line graph format\n\n",
                          color=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def player(self, ctx):
        e = discord.Embed(title="Player Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#player)\n\n"
                                      f"**`{ctx.prefix}player PlayerTag`**\nGet info about a player\n\n"
                                      f"**`{ctx.prefix}troops PlayerTag`**\nGet info about player troops\n\n"
                                      f"**`{ctx.prefix}upgrades PlayerTag`**\nGet info about player troop upgrades\n\n"
                                      f"`PlayerTag` is optional if you have linked an account with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n",
                          color=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def clan(self, ctx):
        e = discord.Embed(title="Clan Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#clan)\n\n"
                                      f"**`{ctx.prefix}clan ClanTag`**\nGet clan basic info\n\n"
                                      f"**`{ctx.prefix}badge ClanTag`**\nGet clan badge in high quality\n\n"
                                      f"**`{ctx.prefix}compo ClanTag`**\nGet clan current TownHall composition\n\n"
                                      f"**`{ctx.prefix}heroes ClanTag`**\nGet all players hero levels for a clan\n\n"
                                      f"**`{ctx.prefix}players ClanTag`**\nGet all players basic info for a clan\n\n"
                                      f"**`{ctx.prefix}trophies ClanTag`**\nGet all players Trophies, Attack and "
                                      f"Defense wins\n\n"
                                      f"**`{ctx.prefix}donations ClanTag`**\nGet all players donations/receive for a "
                                      f"clan\n\n"
                                      f"**`{ctx.prefix}super troops ClanTag`**\nGet a list of clan players with active "
                                      f"super troops\n\n"
                                      f"**`{ctx.prefix}summary donations`**\nGet the overall top 10 donations/receives "
                                      f"for all the clans linked in a server.\n\n"
                                      f"`ClanTag` is optional if you have linked a clan with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n",
                          color=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def war(self, ctx):
        e = discord.Embed(title="War Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#war)\n\n"
                                      f"**`{ctx.prefix}war ClanTag`**\nGet info about current clan war\n\n"
                                      f"**`{ctx.prefix}attacks ClanTag`**\nGet info about the all war attacks of a "
                                      f"clan\n\n"
                                      f"**`{ctx.prefix}remaining ClanTag`**\nGet info for number of remaining attacks "
                                      f"in a war\n\n"
                                      f"`ClanTag` is optional if you have linked a clan with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n",
                          colour=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def misc(self, ctx):
        e = discord.Embed(title="Misc Commands",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#misc)\n\n"
                                      f"**`{ctx.prefix}invite`**\nGet invite link of Bot\n\n"
                                      f"**`{ctx.prefix}about`**\nSome basic information about bot\n\n"
                                      f"**`{ctx.prefix}permissions`**\nGet Bot permissions for a channel\n\n"
                                      f"**`{ctx.prefix}serverinfo`**\nGet details about clans linked in a server\n\n"
                                      f"**`{ctx.prefix}kick PlayerTag`**\nAdd a note for a player with a reason why "
                                      f"kicked!\n\n"
                                      f"**`{ctx.prefix}kick check PlayerTag`**\n\nChecks if there's any past kick "
                                      f"note(s) for a player.",
                          colour=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def config(self, ctx):
        e = discord.Embed(title="Config Commands\n",
                          description=f"Documentation Link : [Click Here]({self.commands_link}#config)\n\n"
                                      f"**`{ctx.prefix}link ClanTag`**\nLinks a Clan to the Channel\n\n"
                                      f"**`{ctx.prefix}unlink ClanTag`**\nUnlinks a ClanTag from the channel if "
                                      f"previously linked\n\n"
                                      f"**`{ctx.prefix}profilerole add @Role`**\nGives permission to a role to force "
                                      f"link clan/account to an user\n\n"
                                      f"**`{ctx.prefix}profilerole remove`**\nDeletes the role permission if configured"
                                      f" earlier.\n\n"
                                      f"**`{ctx.prefix}prefix`**\nChange bot prefix for the Server\n\n"
                                      f"**`{ctx.prefix}resetprefix`**\nReset prefix to default for a server\n\n"
                                      f"**`{ctx.prefix}disable`**\nDisables bot command in channel\n\n"
                                      f"**`{ctx.prefix}enable`**\nEnables bot command in channel if disabled\n\n"
                                      f"**`{ctx.prefix}requirements`**\nUpdate clan requirement for clan embed\n\n"
                                      f"**`{ctx.prefix}timezone location`**\nSets your timezone, Helpful for "
                                      f"activity graphs",
                          colour=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def db(self, ctx):
        e = discord.Embed(title="Help for Database",
                          description=f"Unlike all other Bots,\n"  #
                                      f"{self.bot.user.mention} comes with an easier method to\n"
                                      f"check all villages and clans linked with a user.\n"
                                      f"Now you need not to enter tag for every village/clan.\n\n"
                                      f"You can simply do so by mentioning the number of\n"
                                      f"village/clan you wanna check.\n"
                                      f"Say -\n"
                                      f"If 5 villages are linked with a user, You can directly\n"
                                      f"check 2, 3, 4 or 5 village by directly mentioning the\n"
                                      f"number as - \n"
                                      f"**`+player 2/3/4/5`**\n\n"
                                      f"To check the order in which villages/clans are linked, run -\n"
                                      f"**`+userinfo or +ui command`**\n\n"
                                      f"***Applicable for all Player, Clan War and CWL commands***\n"
                                      f"__`Not Applicable for +clan badge command`__\n\n"
                                      f"**Support**\n"
                                      f"If you are facing any issue with the bot, you can\n"
                                      f"contact us at [Support Server]({self.support})\n\n"
                                      f"**Liked the Bot?**\n"
                                      f"Feel Free to share it with your friends, It's totally\n"
                                      f"free. To get an invite link run **`{ctx.prefix}invite`** command\n"
                                      f"\n[Invite Me]({self.bot.invite}) • [Support Server]({self.support})",
                          colour=self.help_colour, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @setup.error
    async def help_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        else:
            raise exception


def setup(bot):
    bot.add_cog(Help(bot))
