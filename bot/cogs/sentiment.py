"""App feedback monitor - logs mentions of Cora, Spiral, Sparkle, Monologue.

Feedback analysis is now handled by the Dossier service. This cog only
logs app mentions to the bot's local log for debugging.
"""
import logging
from typing import TYPE_CHECKING

from nextcord import Message
from nextcord.ext import commands

from ..config import Config

if TYPE_CHECKING:
    from nextcord.ext.commands import Bot

log = logging.getLogger(__name__)

MONITORED_APPS = ["cora", "spiral", "sparkle", "monologue"]


def _mentions_app(content: str) -> list[str]:
    lower = content.lower()
    return [app for app in MONITORED_APPS if app in lower]


class SentimentAnalyzer(commands.Cog):
    """Cog that logs app feedback mentions in monitored channels."""

    def __init__(self, bot: "Bot"):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: Message) -> None:
        if message.author.bot:
            return
        if not message.guild:
            return
        if not message.content or not message.content.strip():
            return
        if str(message.channel.id) not in Config.MONITORED_CHANNEL_IDS:
            return

        mentioned = _mentions_app(message.content)
        if mentioned:
            log.info(
                f"App mention ({', '.join(mentioned)}) from "
                f"{message.author.display_name} in #{message.channel.name}"
            )


def setup(bot: "Bot") -> None:
    bot.add_cog(SentimentAnalyzer(bot))
