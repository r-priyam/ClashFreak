import random
from datetime import datetime

import discord

from cogs.utils.emojis import labels


async def embed_message(clan, current_labels, emoji, verification_label):
    lab = ""
    for x in current_labels:
        lab += f"{labels[x]} {x}\n"
    e = discord.Embed(title='Clan Verification',
                      description=f"**[{clan.name} - {clan.tag}]({clan.share_link})**\n"
                                  f"Current Clan Labels -\n{lab}\nPlease remove any one of them and set"
                                  f" it to {emoji} **{verification_label}** to verify your clan. *If you have"
                                  f" done this already then please wait for at least **2 minutes before** "
                                  f"running any start command again*. **This is a one time process to "
                                  f"verify that you are the Leader or Co-leader of a clan.**\n\n**You can "
                                  f"change the *Clan Labels* after verification!** 😃\n\n"
                                  f"**NOTE** - You can also verify the Process by Adding Your Account to the bot. "
                                  f"If your account is a Leader/Co-leader in *{clan.name}* then just add your account "
                                  f"to the bot by running `+add base PlayerTag` and then run the any start command again"
                                  f" to verify!",
                      timestamp=datetime.utcnow())
    e.set_thumbnail(url=clan.badge.url)
    return e


async def verification_helper(self, ctx, clan):
    total_labels = ["Clan Wars", "Clan War League", "Trophy Pushing", "Friendly Wars", "Clan Games",
                    "Builder Base",
                    "Base Designing", "International", "Farming", "Donations", "Friendly",
                    "Talkative", "Underdog",
                    "Relaxed", "Competitive", "Newbie Friendly"]
    query = "SELECT guild_id, label, state FROM clan_ver_conf WHERE clan_tag = $1"
    fetch = await ctx.db.fetchrow(query, clan.tag)

    clan_labels = []
    for label in clan.labels:
        clan_labels.append(label.name)
    raw_labels = [label.name for label in clan.labels]
    remaining_labels = [x for x in total_labels + clan_labels if x not in total_labels or x not in clan_labels]
    verification_label = random.choice(remaining_labels)
    emoji = labels[verification_label]

    if not fetch:
        query = """INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state, label) 
                   VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (clan_tag) DO UPDATE SET guild_name = excluded.guild_name,
                   guild_id = excluded.guild_id, clan_name = excluded.clan_name, state = excluded.state, label = excluded.label
                   """
        await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag, False,
                             verification_label)
        self.bot.dispatch('verification_request', ctx, clan, raw_labels, verification_label)
        verification_message = await embed_message(clan, raw_labels, emoji, verification_label)
        return verification_message
    else:
        label_emoji = ""
        guild_id = fetch["guild_id"]
        label = fetch["label"]
        state = fetch["state"]
        if label is not None:
            label_emoji = labels[label]

        if guild_id == ctx.guild.id:
            if state is True:
                return True
            else:
                if label in clan_labels:
                    query = """UPDATE clan_ver_conf SET guild_name = $1, guild_id = $2, clan_name = $3, 
                                            clan_tag = $4, state = $5, label = $6 WHERE clan_tag = $7"""
                    await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag,
                                         True, None, clan.tag)
                    self.bot.dispatch('verification_completion', ctx, clan, raw_labels, label)
                    return True
                else:
                    verification_message = await embed_message(clan, raw_labels, label_emoji, label)
                    return verification_message
        else:
            if label is None:
                query = """UPDATE clan_ver_conf SET label = $1 WHERE clan_tag = $2"""
                await ctx.db.execute(query, verification_label, clan.tag)
                self.bot.dispatch('verification_request', ctx, clan, raw_labels, verification_label)
                verification_message = await embed_message(clan, raw_labels, emoji, verification_label)
                return verification_message
            else:
                if label in clan_labels:
                    query = """UPDATE clan_ver_conf SET guild_name = $1, guild_id = $2, clan_name = $3, 
                                            clan_tag = $4, state = $5, label = $6 WHERE clan_tag = $7"""
                    await ctx.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag,
                                         True, None, clan.tag)
                    self.bot.dispatch('verification_completion', ctx, clan, raw_labels, label)
                    return True
                else:
                    verification_message = await embed_message(clan, raw_labels, label_emoji, label)
                    return verification_message


async def clan_verification(self, ctx, clan):
    if clan.member_count == 0:
        embed = discord.Embed(title="Error",
                              description=f"Looks like clan {clan.name} has 0 member? Cross check your Clan Tag!")
        return embed

    elif ctx.author.id in [554882868091027456, 753235286066200596]:
        return True
    else:
        verification_check = await verification_helper(self, ctx, clan)
        if verification_check is True:
            return True
        query = """SELECT tag FROM players WHERE user_id = $1"""
        fetch = await ctx.db.fetch(query, ctx.author.id)
        if not fetch:
            verification_check = await verification_helper(self, ctx, clan)
            if verification_check is True:
                return True
            return verification_check
        player_clan_tags = []
        async for player in self.bot.coc_events_imp.get_players([n[0] for n in fetch], update_cache=False):
            if player.clan:
                if str(player.role) in ['Leader', 'Co-Leader']:
                    player_clan_tags.append(player.clan.tag if player.clan else None)
        if clan.tag in player_clan_tags:
            query = """INSERT INTO clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state, label) 
                                                       VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT(clan_tag) DO UPDATE set guild_name = $1,
                                                       guild_id = $2, clan_name = $3, clan_tag = $4, state = $5"""
            await self.bot.db.execute(query, ctx.guild.name, ctx.guild.id, clan.name, clan.tag, True, None)
            self.bot.dispatch('verification_completion_player', ctx, clan)
            return True
        else:
            verification_check = await verification_helper(self, ctx, clan)
            if verification_check is True:
                return True
            return verification_check
