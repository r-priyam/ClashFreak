from discord.ext import commands


async def check_permissions(ctx, perms, *, check=all):
    is_owner = await ctx.bot.is_owner(ctx.author)
    if is_owner:
        return True

    resolved = ctx.channel.permissions_for(ctx.author)
    return check(getattr(resolved, name, None) == value for name, value in perms.items())


def has_permissions(*, check=all, **perms):
    async def pred(ctx):
        return await check_permissions(ctx, perms, check=check)
    return commands.check(pred)


async def check_guild_permissions(ctx, perms, *, check=all):
    is_owner = await ctx.bot.is_owner(ctx.author)
    if is_owner:
        return True

    if ctx.guild is None:
        return False

    resolved = ctx.author.guild_permissions
    return check(getattr(resolved, name, None) == value for name, value in perms.items())


def has_guild_permissions(*, check=all, **perms):
    async def pred(ctx):
        return await check_guild_permissions(ctx, perms, check=check)
    return commands.check(pred)


async def check_bot_guild_permissions(ctx, perms, *, check=all):
    if ctx.guild is None:
        return False

    guild = ctx.guild
    me = guild.me if guild is not None else ctx.bot.user

    resolved = ctx.channel.permissions_for(me)
    return check(getattr(resolved, name, None) == value for name, value in perms.items())


def bot_has_permissions(*, check=all, **perms):
    async def pred(ctx):
        return await check_bot_guild_permissions(ctx, perms, check=check)
    return commands.check(pred)

################################################################


def bot_required_perms():
    async def pred(ctx):
        perms = await check_bot_guild_permissions(ctx, {'external_emojis': True, 'manage_messages': True,
                                                        'embed_links': True, 'add_reactions': True})
        if not perms:
            message = "some permissions to process this command. Please double check my permissions in this" \
                      " channel. Permissions to check -\n1. Manage Messages\n2. Use External Emojis\n3. Add Reactions\n4. " \
                      "Embed Links\nI Need These"
            raise commands.BotMissingPermissions([message])
        return True
    return commands.check(pred)


def start_required_perms():
    async def pred(ctx):
        perms = await check_bot_guild_permissions(ctx, {'manage_messages': True, 'embed_links': True})
        if not perms:
            message = "some permissions to process this command. Please double check my permissions in this" \
                      " channel. Permissions to check -\n1. Manage Messages\n2. Embed Links\nI Need These"
            raise commands.BotMissingPermissions([message])
        return True
    return commands.check(pred)


def manage_guild():
    async def pred(ctx):
        is_owner = await ctx.bot.is_owner(ctx.author)
        if is_owner:
            return True

        perms = await check_guild_permissions(ctx, {'manage_guild': True})
        if not perms:
            raise commands.CheckFailure('You are missing **Manage Server** permission to run this command!')
        return True
    return commands.check(pred)