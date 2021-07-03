import discord
import asyncio


class CannotPaginate(Exception):
    pass


class CWLPages:
    def __init__(self, ctx, *, entries, per_page=1, show_entry_count=True) -> None:
        self.bot = ctx.bot
        self.entries = entries
        self.message = ctx.message
        self.channel = ctx.channel
        self.author = ctx.author
        self.per_page = per_page
        pages, left_over = divmod(len(self.entries), self.per_page)
        if left_over:
            pages += 1
        self.maximum_pages = pages
        self.embed = discord.Embed(colour=0x3399ff)
        self.paginating = len(entries) > per_page
        self.show_entry_count = show_entry_count
        self.reaction_emojis = [
            ('1️⃣', self.first_page),
            ('2️⃣', self.second_page),
            ('3️⃣', self.third_page),
            ('4️⃣', self.fourth_page),
            ('5️⃣', self.fifth_page),
            ('6️⃣', self.sixth_page),
            ('7️⃣', self.seventh_page),
        ]

        if ctx.guild is not None:
            self.permissions = self.channel.permissions_for(ctx.guild.me)
        else:
            self.permissions = self.channel.permissions_for(ctx.bot.user)

        if not self.permissions.embed_links:
            raise CannotPaginate('I do not have embed links permission.')

        if not self.permissions.send_messages:
            raise CannotPaginate('I cannot send messages.')

        if self.paginating:
            # verify we can actually use the pagination session
            if not self.permissions.add_reactions:
                raise CannotPaginate('I do not have add reactions permission.')

            if not self.permissions.read_message_history:
                raise CannotPaginate('I do not have Read Message History permission.')

    def get_page(self, page):
        base = (page - 1) * self.per_page
        return self.entries[base:base + self.per_page]

    async def get_content(self, entries, page, *, first=False):
        return None

    async def get_embed(self, entries, page, *, first=False):
        self.prepare_embed(entries, page, first=first)
        return self.embed

    def prepare_embed(self, entries, page, *, first=False):
        p = []
        for index, entry in enumerate(entries, 1 + ((page - 1) * self.per_page)):
            p.append(f'{entry}')

        if self.maximum_pages > 1:
            if self.show_entry_count:
                text = f'Page {page}/{self.maximum_pages} ({len(self.entries)} entries)'
            else:
                text = f'Page {page}/{self.maximum_pages}'

            self.embed.set_footer(text=text)

        if self.paginating and first:
            p.append('')
            p.append('Confused? React with \N{INFORMATION SOURCE} for more info.')

        self.embed.description = '\n'.join(p)

    async def show_page(self, page, *, first=False):
        self.current_page = page
        entries = self.get_page(page)
        content = await self.get_content(entries, page, first=first)
        embed = await self.get_embed(entries, page, first=first)

        if not self.paginating:
            return await self.channel.send(content=content, embed=embed)

        if not first:
            await self.message.edit(content=content, embed=embed)
            return

        self.message = await self.channel.send(content=content, embed=embed)
        counter = 0
        for (reaction, _) in self.reaction_emojis:
            if self.maximum_pages == 1:
                continue
            counter += 1
            await self.message.add_reaction(reaction)
            if counter == self.maximum_pages:
                continue

    async def checked_show_page(self, page):
        if page != 0 and page <= self.maximum_pages:
            await self.show_page(page)

    async def first_page(self):
        """: Goes to the first page."""
        await self.show_page(1)

    async def second_page(self):
        """: Goes to the first page."""
        await self.show_page(2)

    async def third_page(self):
        """: Goes to the first page."""
        await self.show_page(3)

    async def fourth_page(self):
        """: Goes to the first page."""
        await self.show_page(4)

    async def fifth_page(self):
        """: Goes to the first page."""
        await self.show_page(5)

    async def sixth_page(self):
        """: Goes to the first page."""
        await self.show_page(6)

    async def seventh_page(self):
        """: Goes to the last page."""
        await self.show_page(7)

    async def show_current_page(self):
        if self.paginating:
            await self.show_page(self.current_page)

    async def stop_pages(self):
        """stops the interactive pagination session"""
        await self.message.delete()
        self.paginating = False

    def react_check(self, reaction, user):
        if user is None or user.id != self.author.id:
            return False

        if reaction.message.id != self.message.id:
            return False

        for (emoji, func) in self.reaction_emojis:
            if str(reaction.emoji) == emoji:
                self.match = func
                return True
        return False

    async def callback(self):
        pass

    async def paginate(self):
        """Actually paginate the entries and run the interactive loop if necessary."""
        first_page = self.show_page(1, first=True)
        if not self.paginating:
            await first_page
        else:
            # allow us to react to reactions right away if we're paginating
            self.bot.loop.create_task(first_page)

        while self.paginating:
            try:
                reaction, user = await self.bot.wait_for('reaction_add', check=self.react_check, timeout=300.0)
            except asyncio.TimeoutError:
                self.paginating = False
                try:
                    await self.message.clear_reactions()
                except:
                    pass
                finally:
                    break

            try:
                await self.message.remove_reaction(reaction, user)
            except:
                pass

            await self.match()

        await self.callback()
        return


class EmbedPages(CWLPages):
    def prepare_embed(self, entries, page, *, first=False):
        self.embed = entries[0]
