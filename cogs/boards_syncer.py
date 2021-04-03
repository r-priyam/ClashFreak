from discord.ext import commands
from discord.ext import tasks
import discord
import asyncio
from cogs.utils.tasks_helper import embed_update, donation_board
from datetime import datetime


class BoardsSyncer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.clan_embed_update.start()
        self.donation_board_update.start()

    def cog_unload(self):
        self.clan_embed_update.canecl()
        self.donation_board_update.cancel()

    async def safe_update_embed(self, clan_tag, channel_id, message_id, embed):
        query = "UPDATE clanmessage SET toggle = FALSE WHERE clan_tag = $1"
        await asyncio.sleep(2.5)
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan_tag)
            return
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=embed)
        except(discord.Forbidden, discord.NotFound):
            await self.bot.db.execute(query, clan_tag)
            return

    @tasks.loop(minutes=40)
    async def clan_embed_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            return
        else:
            query = "SELECT clan_tag FROM clanmessage WHERE toggle IS TRUE"
            fetch = await self.bot.db.fetch(query)
            for clan_tag in [n[0] for n in fetch]:
                clan = await self.bot.coc_events.get_clan(clan_tag)
                query = "SELECT requirements, channel_id, message_id FROM clanmessage WHERE clan_tag = $1"
                fetch = await self.bot.db.fetch(query, clan_tag)
                message = await embed_update(clan, [n[0] for n in fetch][0])
                await self.safe_update_embed(clan_tag, [n[1] for n in fetch][0], [n[2] for n in fetch][0], message)
            self.bot.clan_embed_sync = datetime.utcnow()

    async def safe_edit_donation_board(self, clan, embed, channel_id, message_one, message_two=None):
        await asyncio.sleep(2.5)
        query = "UPDATE clan_donation_board SET channel_id = NULL WHERE clan_tag = $1"
        try:
            channel = self.bot.get_channel(channel_id) or (await self.bot.fetch_channel(channel_id))
        except discord.HTTPException:
            await self.bot.db.execute(query, clan.tag)
            return
        if clan.member_count <= 30:
            try:
                message = await channel.fetch_message(message_one)
                await message.edit(embed=embed[0])
            except(discord.Forbidden, discord.NotFound):
                await self.bot.db.execute(query, clan.tag)
                return
            if message_two:
                try:
                    message = await channel.fetch_message(message_two)
                    await message.delete()
                    await self.bot.db.execute("UPDATE clan_donation_board SET message_id_2 = NULL WHERE clan_tag = $1",
                                              clan.tag)
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return
        else:
            if not message_two:
                try:
                    message = await channel.fetch_message(message_one)
                    await message.edit(embed=embed[0])
                    message_t = await channel.send(embed=embed[1])
                    await self.bot.db.execute("UPDATE clan_donation_board SET message_id_2 = $1 WHERE clan_tag = $2",
                                              message_t.id, clan.tag)
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return
            else:
                try:
                    message = await channel.fetch_message(message_one)
                    message_2 = await channel.fetch_message(message_two)
                    await message.edit(embed=embed[0])
                    await message_2.edit(embed=embed[1])
                except(discord.Forbidden, discord.NotFound):
                    await self.bot.db.execute(query, clan.tag)
                    return

    @tasks.loop(minutes=60)
    async def donation_board_update(self):
        await self.bot.wait_until_ready()
        if self.bot.maintenance is True:
            return
        else:
            query = "SELECT clan_tag FROM clan_donation_board WHERE channel_id IS NOT NULL"
            fetch = await self.bot.db.fetch(query)
            for clan_tag in [n[0] for n in fetch]:
                clan = await self.bot.coc_events.get_clan(clan_tag)
                updated_message = await donation_board(clan)
                query = "SELECT channel_id, message_id, message_id_2 from clan_donation_board where clan_tag = $1"
                fetch(query, clan_tag)
                await self.safe_edit_donation_board(clan, updated_message, [n[0] for n in fetch][0],
                                                    [n[1] for n in fetch][0], [n[2] for n in fetch][0])

            self.bot.clan_donation_board = datetime.utcnow()


def setup(bot):
    bot.add_cog(BoardsSyncer(bot))