from __future__ import annotations

from discord.ext import commands

from core import ClashFreak, Cog


def deprecated(fmt):
    async def pred(_):
        raise commands.CheckFailure(
            f'This command has been deprecated. Please use `/{fmt}` instead. If you do not see slash commands in '
            'server then please authorize the again with this authorization link - '
            'https://discord.com/oauth2/authorize?client_id=761457566169300992&scope=bot%20applications.'
            'commands&permissions=388208\n\nBot will stop responding to these commands soon and will only listen '
            'to slash commands.'
        )

    return commands.check(pred)


class Deprecated(Cog):
    @commands.command()
    @deprecated('badge')
    async def badge(self, _):
        return

    @commands.command()
    @deprecated('clan')
    async def clan(self, _):
        return

    @commands.command()
    @deprecated('compo')
    async def compo(self, _):
        return

    @commands.command()
    @deprecated('donations')
    async def donations(self, _):
        return

    @commands.command()
    @deprecated('heroes')
    async def heroes(self, _):
        return

    @commands.command()
    @deprecated('players')
    async def players(self, _):
        return

    @commands.command()
    @deprecated('trophies')
    async def trophies(self, _):
        return

    @commands.command(name='super')
    @deprecated('supertroops')
    async def _super_troops(self, _):
        return

    @commands.command(name='summary')
    @deprecated('summarydonations')
    async def _summary_donations(self, _):
        return

    @commands.command()
    @deprecated('start')
    async def start(self, _):
        return

    @commands.command()
    @deprecated('stop')
    async def stop(self, _):
        return

    @commands.command()
    @deprecated('player')
    async def player(self, _):
        return

    @commands.command()
    @deprecated('troops')
    async def troops(self, _):
        return

    @commands.command()
    @deprecated('upgrades')
    async def upgrades(self, _):
        return

    @commands.command()
    @deprecated('add player | clan')
    async def add(self, _):
        return

    @commands.command()
    @deprecated('remove player | clan')
    async def remove(self, _):
        return

    @commands.command()
    @deprecated('forcadd player | clan')
    async def forcelink(self, _):
        return

    @commands.command()
    @deprecated('forceremove player | clan')
    async def forceremove(self, _):
        return

    @commands.command()
    @deprecated('war')
    async def war(self, _):
        return

    @commands.command()
    @deprecated('remaing')
    async def remaining(self, _):
        return

    @commands.command()
    @deprecated('attacks')
    async def attacks(self, _):
        return

    @commands.command()
    @deprecated('seasonattacks')
    async def seasonattacks(self, _):
        return

    @commands.command()
    @deprecated('wardata')
    async def wardata(self, _):
        return

    @commands.command()
    async def help(self, ctx: commands.Context):
        await ctx.send(
            'This command has been removed in favor of the new slash commands since they already contain the '
            'description of what a command does. I am aware that it doesn\'t contain the detailed help so in future '
            'I will try to add custom help command again as per the need.'
        )

    @commands.command()
    async def tournament(self, ctx: commands.Context):
        await ctx.send(
            'This command has been removed completely since because it seems that it is not needed anymore as only '
            '**35** tournaments were created in the last **11** months, _this change is irreversible_.\n\n'
            'So, removed! RIP'
        )

    @commands.command()
    @deprecated('about')
    async def about(self, _):
        return

    @commands.command()
    @deprecated('invite')
    async def invite(self, _):
        return

    @commands.command()
    async def kick(self, ctx: commands.Context):
        await ctx.send(
            'This command has been removed completely since because it seems that it is not needed anymore as only '
            '68 uses in one year, _this change is irreversible_.\n\n'
            'So, removed! RIP'
        )

    @commands.command()
    @deprecated('permissions')
    async def permissions(self, _):
        return

    @commands.command()
    @deprecated('serverinfo')
    async def serverinfo(self, _):
        return

    @commands.command()
    @deprecated('userinfo')
    async def userinfo(self, _):
        return


async def setup(bot: ClashFreak):
    await bot.add_cog(Deprecated(bot))
