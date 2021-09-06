from __future__ import annotations

import datetime

import humanize


class Cooldown:
    def __init__(self, bot, ctx, command) -> None:
        self.bot = bot
        self.ctx = ctx
        self.command = command

    @property
    def get_type(self):
        if self.command.cog_name in ("Start", "Stop"):
            return self.bot.setup_cooldown
        if self.command.cog_name == "Activity":
            return self.bot.activity_cooldown
        if self.command.cog_name == "Cwl":
            return self.bot.cwl_cooldown
        if self.command.cog_name == "Tournament":
            return self.bot.tournmanet_cooldown
        return self.bot.global_cooldown

    async def apply_cooldown(self, ctx) -> bool:
        cooldown_object = self.get_type
        bucket = cooldown_object.get_bucket(self.ctx.message)
        current = self.ctx.message.created_at.timestamp()
        retry_after = bucket.update_rate_limit(current)

        if retry_after:
            time = humanize.naturaldelta(datetime.timedelta(seconds=retry_after))
            text = f"You're on cool down. Try running command again in: {time}"
            await self.ctx.send(embed=ctx.error_helper.error_embed(text))
            return False
        return True
