from discord.ext import commands


async def check_guild_permissions(ctx, perms, *, check=all):
    is_owner = await ctx.bot.is_owner(ctx.author)
    if is_owner:
        return True

    if ctx.guild is None:
        return False

    resolved = ctx.author.guild_permissions
    return check(getattr(resolved, name, None) == value for name, value in perms.items())


async def check_bot_guild_permissions(ctx, perms, *, check=all):
    if ctx.guild is None:
        return False

    guild = ctx.guild
    me = guild.me if guild is not None else ctx.bot.user

    resolved = ctx.channel.permissions_for(me)
    return check(getattr(resolved, name, None) == value for name, value in perms.items())


def bot_required_perms():  # Required permissions by bot to run commands. IMPORTANT for BOT. Raises BotMissingPerms
    async def pred(ctx):
        perms = await check_bot_guild_permissions(
            ctx, {"external_emojis": True, "manage_messages": True, "embed_links": True, "add_reactions": True}
        )
        if not perms:
            message = (
                "some permissions to process this command. Please double check my permissions in this "
                "channel. Permissions to check -\n1. Manage Messages\n2. Use External Emojis\n3. Add "
                "Reactions\n4. Embed Links\nI Need These"
            )
            raise commands.BotMissingPermissions([message])
        return True

    return commands.check(pred)


def start_required_perms():  # Required permissions to run start commands. IMPORTANT for BOT. Raises BotMissingPerms
    async def pred(ctx):
        perms = await check_bot_guild_permissions(ctx, {"manage_messages": True, "embed_links": True})
        if not perms:
            message = (
                "some permissions to process this command. Please double check my permissions in this"
                " channel. Permissions to check -\n1. Manage Messages\n2. Embed Links\nI Need These"
            )
            raise commands.BotMissingPermissions([message])
        return True

    return commands.check(pred)


def manage_guild():  # Required permissions to run some command
    async def pred(ctx):
        is_owner = await ctx.bot.is_owner(ctx.author)
        if is_owner:
            return True

        perms = await check_guild_permissions(ctx, {"manage_guild": True})
        if not perms:
            raise commands.MissingPermissions(["**Manage Server**"])
        return True

    return commands.check(pred)


def is_admin():
    async def pred(ctx):
        is_owner = await ctx.bot.is_owner(ctx.author)
        if is_owner:
            return True

        perms = await check_guild_permissions(ctx, {"administrator": True})
        if not perms:
            raise commands.MissingPermissions(["**Administrator**"])
        return True

    return commands.check(pred)


def manage_profile():
    async def pred(ctx):
        is_owner = await ctx.bot.is_owner(ctx.author)
        if is_owner:
            return True

        perms = await check_guild_permissions(ctx, {"administrator": True})
        if not perms:
            query = """SELECT profile_managing_role FROM guilds_config WHERE guild_id = $1"""
            fetch = await ctx.db.fetchrow(query, ctx.guild.id)
            if not fetch:
                raise commands.MissingPermissions(["**Administrator**"])

            if any(r.id == fetch["profile_managing_role"] for r in ctx.author.roles):
                return True
            raise commands.MissingPermissions(["**Administrator**"])
        return True

    return commands.check(pred)


def text_channel_only():
    def predicate(ctx) -> bool:
        if ctx.channel.type in ("news_thread", "public_thread", "private_thread"):
            raise commands.BadArgument("This command can only be used in Text Channel, Not in Thread.")
        return True

    return commands.check(predicate)
