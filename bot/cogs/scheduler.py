"""Daily summary scheduler using Dossier API."""
import nextcord
from nextcord.ext import commands, tasks
from nextcord import Interaction, Color
from datetime import datetime, timedelta
from typing import Optional
import pytz
import logging

from bot.config import Config
from bot.dossier_client import DossierClient

logger = logging.getLogger(__name__)


class DailySummaryScheduler(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.dossier = DossierClient(Config.DOSSIER_API_URL, Config.DOSSIER_API_KEY)
        self.summary_channel_id: Optional[str] = "1467997889987874980"
        self.last_run: Optional[datetime] = None
        self.schedule_daily.start()

    def cog_unload(self):
        self.schedule_daily.cancel()

    async def _get_summary(self) -> tuple[str, int]:
        """Fetch a feedback summary from Dossier for the period since last run."""
        if self.last_run:
            since = self.last_run.strftime("%Y-%m-%d")
        else:
            since = (datetime.now(pytz.UTC) - timedelta(hours=24)).strftime("%Y-%m-%d")

        until = datetime.now(pytz.UTC).strftime("%Y-%m-%d")
        self.last_run = datetime.now(pytz.UTC)

        summary, feedback_count = await self.dossier.get_summary(since, until)
        return summary, feedback_count

    @tasks.loop(hours=24)
    async def schedule_daily(self):
        if not self.summary_channel_id:
            return
        channel = self.bot.get_channel(int(self.summary_channel_id))
        if not channel:
            return
        summary, feedback_count = await self._get_summary()
        embed = nextcord.Embed(
            title="Daily Feedback Summary",
            description=summary,
            color=Color.blue(),
            timestamp=datetime.now(pytz.UTC)
        )
        embed.set_footer(text=f"Based on {feedback_count} feedback records")
        await channel.send(embed=embed)

    @schedule_daily.before_loop
    async def before_schedule_daily(self):
        await self.bot.wait_until_ready()
        et = pytz.timezone(Config.SUMMARY_TIMEZONE)
        now = datetime.now(et)
        target = now.replace(hour=Config.SUMMARY_HOUR, minute=0, second=0, microsecond=0)
        if now >= target:
            target += timedelta(days=1)
        wait_seconds = (target - now).total_seconds()
        logger.info(f"Daily summary scheduled for {Config.SUMMARY_HOUR}:00 AM ET")
        import asyncio
        await asyncio.sleep(wait_seconds)

    @nextcord.slash_command(name="summary", description="Get a feedback summary now")
    async def summary_command(self, interaction: Interaction):
        await interaction.response.defer()
        summary, feedback_count = await self._get_summary()
        embed = nextcord.Embed(
            title="Feedback Summary",
            description=summary,
            color=Color.blue(),
            timestamp=datetime.now(pytz.UTC)
        )
        embed.set_footer(text=f"Based on {feedback_count} feedback records")
        await interaction.followup.send(embed=embed)

    @nextcord.slash_command(name="setchannel", description="Set the channel for daily summaries")
    async def set_channel_command(self, interaction: Interaction, channel: nextcord.TextChannel):
        self.summary_channel_id = str(channel.id)
        await interaction.response.send_message(f"Summaries will be posted to {channel.mention}")


def setup(bot: commands.Bot):
    bot.add_cog(DailySummaryScheduler(bot))
