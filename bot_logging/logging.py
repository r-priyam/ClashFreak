import datetime
import logging

import discord

from bot_logging.webhooks import EmbedWebhookLogger

__all__ = ("WebhookHandler",)

ZWSP = "\N{ZERO WIDTH SPACE}"


def codeblock(text, *, language: str = "") -> str:
    return f"```{language}\n{text}\n```"


class WebhookHandler(logging.Handler):
    _colours = {
        logging.DEBUG: discord.Colour.light_grey(),
        logging.INFO: discord.Colour.gold(),
        logging.WARNING: discord.Colour.orange(),
        logging.ERROR: discord.Colour.red(),
        logging.CRITICAL: discord.Colour.dark_red(),
    }

    def __init__(self, webhook_url: str, level: int = logging.NOTSET) -> None:
        super().__init__(level)
        self._webhook_logger = EmbedWebhookLogger(webhook_url)

    def emit(self, record: logging.LogRecord) -> None:
        self.format(record)

        message = f'{record.message}\n{record.exc_text or ""}'
        message = message[:1987] + "..." if len(message) > 1987 else message

        self._webhook_logger.log(
            discord.Embed(
                colour=self._colours.get(record.levelno, discord.Embed.Empty),
                title=record.name,
                description=codeblock(message, language="py"),
                timestamp=datetime.datetime.utcnow(),
            )
        )
