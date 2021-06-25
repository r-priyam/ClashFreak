import asyncio
import datetime
import itertools
import logging
import logging.handlers
import math

import discord
from google.cloud import logging as glogging
import pytz

import config


def setup_logging(bot):
    if not config.live:
        return
    google_log_client = glogging.Client.from_service_account_json('clash_freak.json')
    google_log_client.setup_logging()

    # bot.message_log = google_log_client.logger('messages')
    # bot.command_log = google_log_client.logger('commands')
    # bot.guild_log = google_log_client.logger('guilds')
    # bot.clan_log = google_log_client.logger('clans')
    # bot.google_logger = google_log_client.logger('syncer')
    # bot.board_log = google_log_client.logger('boards')

    logging.getLogger('discord').setLevel(logging.INFO)
    logging.getLogger('discord.http').setLevel(logging.WARNING)
    logging.getLogger('discord.state').setLevel(logging.WARNING)
    logging.getLogger('websockets.protocol').setLevel(logging.WARNING)
    logging.getLogger('coc').setLevel(logging.INFO)
    logging.getLogger('coc.events').setLevel(logging.INFO)
    logging.getLogger('coc.http').setLevel(logging.INFO)

    log = logging.getLogger()
    log.setLevel(logging.INFO)
    dt_fmt = datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%d-%m-%Y %H:%M:%S %Z')
    fmt = logging.Formatter('[{asctime}] [{levelname:<7}] {name}: {message}', dt_fmt, style='{')
    handler = logging.FileHandler(filename='ClashFreak.log', encoding='utf-8', mode='w')
    handler.setLevel(logging.INFO)
    handler.setFormatter(fmt)
    log.addHandler(handler)

    bot.error_webhooks = itertools.cycle([discord.Webhook.partial(
        id=781542034330484766,
        token='Lu5P-_e2PgjySsBgf5SOnV1VxRWAnG78MtMrFupf1WmRcBTs_Uphl153-9ivgWf8EK_s',
        adapter=discord.AsyncWebhookAdapter(session=bot.session)
    )])

    # noinspection PyBroadException
    class DiscordHandler(logging.NullHandler):
        def handle(self, record):
            if not config.live:
                return
            if record.levelno < 20:
                return

            to_send = fmt.format(record)

            messages = []
            for i in range(math.ceil(len(to_send) / 1950)):
                messages.append(to_send[i * 1950:(i + 1) * 1950])

            for n in messages:
                try:
                    asyncio.ensure_future(next(bot.error_webhooks).send(f'```\n{n}\n```'))
                except:
                    pass

        def emit(self, record):
            self.handle(record)

    discord_hndlr = DiscordHandler()
    discord_hndlr.setLevel(logging.INFO)
