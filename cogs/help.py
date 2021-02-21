import discord
from discord.ext import commands
from datetime import datetime

main_help = 0x1faaea
sub_help = 0x1faaea


class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def help(self, ctx):
        if ctx.invoked_subcommand is None and ctx.message.content == f"{self.bot.prefixes.get(ctx.guild.id, '+')}help":
            e = discord.Embed(colour=main_help)
            e.add_field(name='Setup', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help setup`**")
            e.add_field(name='Profile', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help profile`**")
            e.add_field(name='Player', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help player`**")
            e.add_field(name='Clan', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help clan`**")
            e.add_field(name='Clan War', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help war`**")
            e.add_field(name='CWL', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help cwl`**")
            e.add_field(name='Config', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help config`**")
            e.add_field(name='Misc', value=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help misc`**")
            e.add_field(name='Support', value="**[Support Server](https://discord.gg/VmK3hQmysq)**")
            e.set_author(name='Clash Freak Help commands', icon_url=self.bot.user.avatar_url)
            e.set_thumbnail(url=self.bot.user.avatar_url)
            await ctx.send(embed=e)
        else:
            await ctx.send(embed=discord.Embed(description=f"<:red:770283275246632981> Couldn't find anything.\nCheck help commands by running "
                                                           f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}help`**\n**Support Server - https://discord.gg/VmK3hQmysq**", colour=0xff3333))

    @help.command()
    async def setup(self, ctx):
        e = discord.Embed(title=f"Help for setup\n",
                          description=f""
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start embed [ClanTag]`**\nStarts the auto-updating clan embed message in channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start clanlog [ClanTag]`**\nStarts the clan members-log in respective channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start cgboard [ClanTag]`**\nStarts the clan games points board\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start warfeed [ClanTag]`**\nStarts the clan war feed for a clan in channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start lastonline [ClanTag]`**\nStarts the last online board for a clan in channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}start donationboard [ClanTag]`**\nStarts the clan donation board in respective channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop embed [ClanTag]`**\nStops clan embed message in a channel if enabled\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop clanlog [ClanTag]`**\nStops clan member log in a channel if enabled\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop cgboard [ClanTag]`**\nStops clan games points board in a channel if enabled\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop warfeed [ClanTag]`**\nStops clan war feed in a channel if enabled\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop lastonline [ClanTag]`**\nStops the last online board in a channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stop donationboard [ClanTag]`**\nStops clan donation board in a channel if enabled\n\n"
                                      f"**Liked the Bot?**\n"
                                      f"Feel Free to share it with your friends, It's totally\n"
                                      f"free. To get an invite link run `{self.bot.prefixes.get(ctx.guild.id, '+')}invite` command.\n"
                                      f"**Need more help?**\n**[Support Server](https://discord.gg/VmK3hQmysq)**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def cwl(self, ctx):
        e = discord.Embed(title=f"Help for CWL\n",
                          description=f""
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl war [ClanTag]`**\nGet info for current cwl war\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl squad [ClanTag]`**\nGet a list of all players in CWL\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl stars [ClanTag]`**\nGet a list of total stars of players in CWL\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl roster [ClanTag]`**\nGet a list of all clans composition in CWL\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl rounds [ClanTag]`**\nGet war info for the available rounds in CWL\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl players [ClanTag]`**\nGet a list of Players in war for clan and opponent\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}cwl attacks [ClanTag]`**\nGet a list of attacks for the available rounds in CWL\n\n"
                                      f"**ClanTag** is optional if you have linked a clan with bot.\n"
                                      f"**If you have linked any clan to __Bot__ then you can\nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}clan command 1 or 2`**\n"
                                      f"Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for further help.\n\n"
                                      f"\n**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def profile(self, ctx):
        e = discord.Embed(title=f"Help for Profile\n",
                          description=f""
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}add base [PlayerTag]`**\nAliases - b\nLinks an account to user\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}add clan [ClanTag]`**\nAliases - c\nLinks a clan to user\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}remove base [PlayerTag]`**\nAliases - b\nRemoves linked account from user\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}remove clan [ClanTag]`**\nAliases - c\nRemoves linked clan from user\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}userinfo (optional member)`**\nAliases - ui\nGives a list of bases/clans linked with user\n"
                                      f"\n**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def player(self, ctx):
        e = discord.Embed(title=f"Help for Player\n",
                          description=f""
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}player info [PlayerTag]`**\nAliases - i\nGet info about a player\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}player troop [PlayerTag]`**\nAliases - t, units\nGet info about player troops\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}player clan [PlayerTag]`**\nAliases - c\nGet info about a player clan\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}player upgrade [PlayerTag]`**\nAliases - c\nGet info about player troop upgrades\n\n"
                                      f"**PlayerTag** is optional if you have linked an account with bot.\n"
                                      f"**If you have linked any account to __Bot__ then you can\nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}player command 1 or 2`**\n"
                                      f"Run **{self.bot.prefixes.get(ctx.guild.id, '+')}help db** for further help.\n\n"
                                      f"**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def clan(self, ctx):
        e = discord.Embed(title=f"Help for Clan\n",
                          description=f""
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan info [ClanTag]`**\nAliases - i\nGet clan basic info\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan badge [ClanTag]`**\nAliases - b\nGet clan badge in high quality\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan compo [ClanTag]`**\nAliases - co\nGet clan current TownHall composition\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan heroes [ClanTag]`**\nAliases - h\nGet all players hero levels for a clan\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan players [ClanTag]`**\nAliases - p\nGet all players basic info for a clan\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}clan donation [ClanTag]`**\nAliases - d\nGet all players donations/receive for a clan\n\n"
                                      f"**ClanTag** is optional if you have linked a clan with bot.\n"
                                      f"**If you have linked any clan to __Bot__ then you can\nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}clan command 1 or 2`**\n"
                                      f"Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for further help.\n\n"
                                      f"**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          color=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def war(self, ctx):
        e = discord.Embed(title=f"Help for War\n",
                          description=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}war [ClanTag]`**\nGet info about current clan war\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}attacks [ClanTag]`**\nGet info for number of remaining attacks in a war\n\n"
                                      f"**ClanTag** is optional if you have linked a clan with bot.\n"
                                      f"**If you have linked any clan to __Bot__ then you can\nalso do `{self.bot.prefixes.get(ctx.guild.id, '+')}command 1 or 2`**\n"
                                      f"Run {self.bot.prefixes.get(ctx.guild.id, '+')}help db for further help.\n\n"
                                      f"**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def misc(self, ctx):
        e = discord.Embed(title=f"Help for Misc\n",
                          description=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}invite`**\nGet invite link of Bot\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}stats`**\nGet stats of Bot\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}permissions`**\nGet Bot permissions for a channel\n\n"
                                      f"**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def config(self, ctx):
        e = discord.Embed(title=f"Help for Config\n",
                          description=f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}prefix`**\nChange bot prefix for the Server\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}resetprefix`**\nReset prefix to default for a server\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}disable`**\nDisables bot command in channel\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}enable`**\nEnables bot command in channel if disabled\n\n"
                                      f"**`{self.bot.prefixes.get(ctx.guild.id, '+')}requirements`**\nUpdate clan requirement for clan embed\n\n"
                                      f"**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)

    @help.command()
    async def db(self, ctx):
        e = discord.Embed(title=f"Help for Database",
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
                                      f"**`+player info 2/3/4/5`**\n\n"
                                      f"To check the order in which villages/clans are linked, run -\n"
                                      f"**`+userinfo or +ui command`**\n\n"
                                      f"***Applicable for all Player, Clan and War commands***\n"
                                      f"__`Not Applicable for +clan badge command`__\n\n"
                                      f"**Support**\n"
                                      f"If you are facing any issue with the bot, you can\n"
                                      f"contact us at **[Support Server](https://discord.gg/VmK3hQmysq)**\n\n"
                                      f"**Liked the Bot?**\n"
                                      f"Feel Free to share it with your friends, It's totally\n"
                                      f"free. To get an invite link run **`{self.bot.prefixes.get(ctx.guild.id, '+')}invite`** command\n"
                                      f"\n**[Invite Me]({self.bot.invite}) • [Support Server](https://discord.gg/VmK3hQmysq)**",
                          colour=sub_help, timestamp=datetime.utcnow())
        e.set_footer(text=self.bot.user.name, icon_url=self.bot.user.avatar_url)
        await ctx.send(embed=e)


def setup(bot):
    bot.add_cog(Help(bot))
