import asyncio
from datetime import datetime

import discord
from discord.ext import commands

from cogs.utils import checks

main_help = 0x1faaea
sub_help = 0x1faaea


# noinspection PyBroadException
class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.support = "https://discord.gg/VmK3hQmysq"

    @staticmethod
    def get_command_signature(command):
        parent = command.full_parent_name
        if len(command.aliases) > 0:
            aliases = ' | '.join(command.aliases)
            fmt = f'[{command.name} | {aliases}]'
            if parent:
                fmt = f'{parent} {fmt}'
            alias = fmt
        else:
            alias = command.name if not parent else f'{parent} {command.name}'
        return f'{alias} {command.signature}'

    def common_command_formatting(self, embed_like, command):
        embed_like.title = self.get_command_signature(command)
        if command.description:
            embed_like.description = f'{command.description}\n\n{command.help}'
        else:
            embed_like.description = command.help or 'No help found...'

    @commands.group(invoke_without_command=True)
    async def help(self, ctx):
        if ctx.invoked_subcommand is None and ctx.message.content == f"{ctx.prefix}help":
            e = discord.Embed(colour=main_help)
            e.add_field(name='Setup', value=f"**`{ctx.prefix}help setup`**")
            e.add_field(name='Clan/Player Activity', value=f"**`{ctx.prefix}help activity`**")
            e.add_field(name='Profile', value=f"**`{ctx.prefix}help profile`**")
            e.add_field(name='Player', value=f"**`{ctx.prefix}help player`**")
            e.add_field(name='Clan', value=f"**`{ctx.prefix}help clan`**")
            e.add_field(name='Clan War', value=f"**`{ctx.prefix}help war`**")
            e.add_field(name='CWL', value=f"**`{ctx.prefix}help cwl`**")
            e.add_field(name='Tournament', value=f"**`{ctx.prefix}help tournament`**")
            e.add_field(name='Config', value=f"**`{ctx.prefix}help config`**")
            e.add_field(name='Misc', value=f"**`{ctx.prefix}help misc`**")
            e.add_field(name='Support', value=f"**[Support Server]({self.support})**")
            e.add_field(name="Support Us", value="**[Support Us On Patreon](https://www.patreon.com/clashfreak)**")
            e.set_author(name='Clash Freak Help commands', icon_url=self.bot.user.avatar_url)
            e.set_thumbnail(url=self.bot.user.avatar_url)
            e.set_footer(text=f"Use {ctx.prefix}help command for more info on a category.")
            await ctx.send(embed=e)
        else:
            await ctx.send(embed=discord.Embed(
                description=f"<:red:770283275246632981> Couldn't find anything.\nCheck help commands by running "
                            f"**`{ctx.prefix}help`**\n**[Join Bot Support Server]({self.support})**",
                colour=0xff3333))

    @help.command()
    @checks.bot_required_perms()
    async def setup(self, ctx):
        e = discord.Embed(title="Help for Start Commands\n", colour=sub_help, timestamp=datetime.utcnow())
        e.description = f"**`{ctx.prefix}start embed ClanTag`**\nStarts the auto-updating clan promotional embed message in channel\n\n" \
                        f"**`{ctx.prefix}start clanlog ClanTag`**\nStarts the clan members-log in respective channel\n\n" \
                        f"**`{ctx.prefix}start cgboard ClanTag`**\nStarts the clan games points board\n\n" \
                        f"**`{ctx.prefix}start warfeed ClanTag`**\nStarts the clan war feed for a clan in channel\n\n" \
                        f"**`{ctx.prefix}start donation ClanTag`**\nStarts the donations feed for a clan in channel\n\n" \
                        f"**`{ctx.prefix}start boost ClanTag`**\nStarts the Super Troops Board for a clan in channel\n\n" \
                        f"**`{ctx.prefix}start lastonline ClanTag`**\nStarts the last online board for a clan in channel\n\n" \
                        f"**`{ctx.prefix}start donationboard ClanTag`**\nStarts the clan donation board in respective channel\n\n" \
                        f"**Liked the Bot?**\n" \
                        f"Feel Free to share it with your friends, It's totally\n" \
                        f"free. To get an invite link run `{ctx.prefix}invite` command.\n" \
                        f"Need more help?\n**[Join Bot Support Server]({self.support})**"
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        message = await ctx.send(embed=e)
        reactions = ["<:backward:830474679411933216>", "<:forward:830474647463002162>", "<:plus:830474007857332275>"]
        for reaction in reactions:
            await message.add_reaction(reaction)
        while True:
            embed = discord.Embed(title="Help for Stop Commands\n",
                                  description=f"**`{ctx.prefix}stop embed ClanTag`**\nStops clan embed message in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop clanlog ClanTag`**\nStops clan member log in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop cgboard ClanTag`**\nStops clan games points board in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop warfeed ClanTag`**\nStops clan war feed in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop donation ClanTag`**\nStops donation feed in a channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop boost ClanTag`**\nStops the Super Troops Board in channel if enabled\n\n"
                                              f"**`{ctx.prefix}stop lastonline ClanTag`**\nStops the last online board in a channel\n\n"
                                              f"**`{ctx.prefix}stop donationboard ClanTag`**\nStops clan donation board in a channel if enabled\n\n"
                                              f"**Liked the Bot?**\n"
                                              f"Feel Free to share it with your friends, It's totally\n"
                                              f"free. To get an invite link run `{ctx.prefix}invite` command.\n"
                                              f"Need more help?\n**[Join Bot Support Server]({self.support})**",
                                  colour=sub_help, timestamp=datetime.utcnow())
            embed.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
            try:
                reaction, user = await self.bot.wait_for("reaction_add",
                                                         check=lambda r, u: r.message.id == message.id and str(
                                                             r) in reactions and u == ctx.author, timeout=120.0)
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
        e = discord.Embed(title="Help for CWL\n", colour=sub_help, timestamp=datetime.utcnow())
        e.description = f"**`{ctx.prefix}cwl war ClanTag`**\nGet info for current cwl war\n\n" \
                        f"**`{ctx.prefix}cwl squad ClanTag`**\nGet a list of all players in CWL\n\n" \
                        f"**`{ctx.prefix}cwl ranks ClanTag`**\nGet a clans leaderboard in CWL\n\n" \
                        f"**`{ctx.prefix}cwl stars ClanTag`**\nGet a list of total stars of players in CWL\n\n" \
                        f"**`{ctx.prefix}cwl roster ClanTag`**\nGet a list of all clans composition in CWL\n\n" \
                        f"**`{ctx.prefix}cwl rounds ClanTag`**\nGet war info for the available rounds in CWL\n\n" \
                        f"**`{ctx.prefix}cwl players ClanTag`**\nGet a list of Players in war for clan and opponent\n\n" \
                        f"**`{ctx.prefix}cwl export ClanTag`**\nExport Current CWL data into Excel sheet\n\n" \
                        f"**`{ctx.prefix}cwl attacks ClanTag`**\nGet a list of attacks for the available rounds in CWL\n\n" \
                        f"`ClanTag` is optional if you have linked a clan with bot. " \
                        f"Run `{ctx.prefix}help profile` for more info.\n\n"
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def tournament(self, ctx):
        e = discord.Embed(title="Help for Tournament\n", colour=sub_help, timestamp=datetime.utcnow())
        e.description = f"**`{ctx.prefix}tournament create Tournament Name`**\nCreate a Tournament\n\n" \
                        f"**`{ctx.prefix}tournament cancel Tournament ID`**\nStop ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament register ID PlayerTag`**\nRegister for ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament unregister ID PlayerTag`**\nUnResister for ongoing Tournament\n\n" \
                        f"**`{ctx.prefix}tournament info ID`**\nGet Tournament info for the provided ID\n\n" \
                        f"**`{ctx.prefix}tournament applications ID`**\nGet a list of Players registered for the Tournament\n\n" \
                        f"**`{ctx.prefix}tournament stats`**\nGet info about all the Tournaments in a Server\n\n" \
                        f"**`{ctx.prefix}tournament active`**\nGet a list of all the Active Tournaments in a Server\n\n" \
                        f"Need more help?\n**[Join Bot Support Server]({self.support})**"
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def profile(self, ctx):
        e = discord.Embed(title="Help for Profile\n",
                          description=f"**`{ctx.prefix}add base PlayerTag`**\nLinks an account to user\n\n"
                                      f"**`{ctx.prefix}add clan ClanTag`**\nLinks a clan to user\n\n"
                                      f"**`{ctx.prefix}remove base PlayerTag`**\nRemoves linked account from user\n\n"
                                      f"**`{ctx.prefix}remove clan ClanTag`**\nRemoves linked clan from user\n\n"
                                      f"**`{ctx.prefix}userinfo (optional member)`**\nGives a list of bases/clans linked with user\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def activity(self, ctx):
        e = discord.Embed(title="Help for Clan/Player Activity\n",
                          description=f"**In order to get the activity data your Clan Last Online Board should be enabled. {ctx.prefix}help setup for more info.**\n\n"
                                      f"**`{ctx.prefix}activity bar ClanTag`**\nGet average activity recorded data for a clan in Bar graph format\n\n"
                                      f"**`{ctx.prefix}activity bar PlayerTag`**\nGet average activity recorded data for a player in Bar graph format\n\n"
                                      f"**`{ctx.prefix}activity line ClanTag`**\nGet average activity recorded data for a clan in Line graph format\n\n"
                                      f"**`{ctx.prefix}activity line PlayerTag`**\nGet average activity recorded data for a player in Line graph format\n\n"
                                      # f"`PlayerTag` is optional if you have linked an account with bot. "
                                      # f"Run `{ctx.prefix}help profile` for more info.\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def player(self, ctx):
        e = discord.Embed(title="Help for Player\n",
                          description=f"**`{ctx.prefix}player PlayerTag`**\nGet info about a player\n\n"
                                      f"**`{ctx.prefix}troops PlayerTag`**\nGet info about player troops\n\n"
                                      f"**`{ctx.prefix}upgrades PlayerTag`**\nGet info about player troop upgrades\n\n"
                                      f"`PlayerTag` is optional if you have linked an account with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def clan(self, ctx):
        e = discord.Embed(title="Help for Clan\n",
                          description=f"**`{ctx.prefix}clan ClanTag`**\nGet clan basic info\n\n"
                                      f"**`{ctx.prefix}badge ClanTag`**\nGet clan badge in high quality\n\n"
                                      f"**`{ctx.prefix}compo ClanTag`**\nGet clan current TownHall composition\n\n"
                                      f"**`{ctx.prefix}heroes ClanTag`**\nGet all players hero levels for a clan\n\n"
                                      f"**`{ctx.prefix}players ClanTag`**\nGet all players basic info for a clan\n\n"
                                      f"**`{ctx.prefix}trophies ClanTag`**\nGet all players Trophies, Attack and Defense wins\n\n"
                                      f"**`{ctx.prefix}donations ClanTag`**\nGet all players donations/receive for a clan\n\n"
                                      f"**`{ctx.prefix}super troops ClanTag`**\nGet a list of clan players with active super troops\n\n"
                                      f"`ClanTag` is optional if you have linked a clan with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def war(self, ctx):
        e = discord.Embed(title="Help for War\n",
                          description=f"**`{ctx.prefix}war ClanTag`**\nGet info about current clan war\n\n"
                                      f"**`{ctx.prefix}attacks ClanTag`**\nGet info about the all war attacks of a clan\n\n"
                                      f"**`{ctx.prefix}remaining ClanTag`**\nGet info for number of remaining attacks in a war\n\n"
                                      f"`ClanTag` is optional if you have linked a clan with bot. "
                                      f"Run `{ctx.prefix}help profile` for more info.\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def misc(self, ctx):
        e = discord.Embed(title="Help for Misc\n",
                          description=f"**`{ctx.prefix}invite`**\nGet invite link of Bot\n\n"
                                      f"**`{ctx.prefix}about`**\nSome basic information about bot\n\n"
                                      f"**`{ctx.prefix}permissions`**\nGet Bot permissions for a channel\n\n"
                                      f"**`{ctx.prefix}serverinfo`**\nGet details about clans linked in a server\n\n"
                                      f"**`{ctx.prefix}kick PlayerTag`**\nAdd a note for a player with a reason why kicked!\n\n"
                                      f"**`{ctx.prefix}kick check PlayerTag`**\n\nChecks if there's any past kick note(s) for a player.\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def config(self, ctx):
        e = discord.Embed(title="Help for Config\n",
                          description=f"**`{ctx.prefix}prefix`**\nChange bot prefix for the Server\n\n"
                                      f"**`{ctx.prefix}resetprefix`**\nReset prefix to default for a server\n\n"
                                      f"**`{ctx.prefix}disable`**\nDisables bot command in channel\n\n"
                                      f"**`{ctx.prefix}link ClanTag`**\nLinks a Clan to the Channel\n\n"
                                      f"**`{ctx.prefix}unlink ClanTag`**\nUnlinks a ClanTag from the channel if previously linked\n\n"
                                      f"**`{ctx.prefix}enable`**\nEnables bot command in channel if disabled\n\n"
                                      f"**`{ctx.prefix}requirements`**\nUpdate clan requirement for clan embed\n\n"
                                      f"**`{ctx.prefix}timezone location`**\nSets your timezone, Helpful for Activity graphs\n\n"
                                      f"**[Invite Bot]({self.bot.invite}) | [Join Bot Support Server]({self.support})**",
                          colour=sub_help, timestamp=datetime.utcnow())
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
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @setup.error
    async def help_error(self, ctx, exception):
        error = getattr(exception, 'original', exception)
        if isinstance(error, commands.BotMissingPermissions):
            return await ctx.send(str(error))
        else:
            raise error


def setup(bot):
    bot.add_cog(Help(bot))
