import datetime

import discord


class EmbedUtil:
    def __init__(self, bot):
        self.bot = bot
        self.timestamp = datetime.datetime.utcnow()

    @staticmethod
    def error_embed(description):
        embed = discord.Embed(title='Error', description=description, color=0xff3333)
        embed.timestamp = datetime.datetime.utcnow()
        return embed

    @staticmethod
    def update_embed(embed, title=None, desc=None, ts=False,
                     author=None, thumbnail=None, image=None, footer=None,
                     footer_image=None):
        if title:
            embed.title = title
        if desc:
            embed.description = desc
        if ts is True:
            embed.timestamp = datetime.datetime.utcnow()
        if author:
            embed.set_author(name=author.name, icon_url=author.avatar_url)
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        if image:
            embed.set_image(url=image)
        embed.set_footer(text=embed.footer.text if not footer else footer,
                         icon_url=embed.footer.icon_url if not footer_image else footer_image)
        return embed
