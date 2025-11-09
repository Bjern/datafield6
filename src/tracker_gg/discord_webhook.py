"""Discord webhook client."""

import logging
from datetime import UTC, datetime

import httpx

from .models import PlayerStats

logger = logging.getLogger(__name__)


class DiscordWebhookError(Exception):
    """Exception raised for Discord webhook errors."""

    pass


class DiscordWebhookClient:
    """Client for posting messages to Discord webhooks."""

    def __init__(self, webhook_url: str, timeout: float = 10.0, max_retries: int = 3):
        """
        Initialize the Discord webhook client.

        Args:
            webhook_url: Discord webhook URL
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.webhook_url = webhook_url
        self.timeout = timeout
        self.max_retries = max_retries

    def _create_embed(self, stats: PlayerStats) -> dict:
        """
        Create a Discord embed for player stats.

        Args:
            stats: PlayerStats object

        Returns:
            Dictionary representing a Discord embed
        """
        return {
            "title": f"{stats.display_name} - BF6 Stats",
            "color": 3447003,  # Blue color
            "fields": [
                {
                    "name": "🏆 Matches Won",
                    "value": f"{stats.matches_won.display_value} ({stats.matches_won.format_percentile()})",
                    "inline": True,
                },
                {
                    "name": "💀 Matches Lost",
                    "value": f"{stats.matches_lost.display_value} ({stats.matches_lost.format_percentile()})",
                    "inline": True,
                },
                {
                    "name": "📊 Win Rate",
                    "value": f"{stats.win_rate:.1f}%",
                    "inline": True,
                },
                {
                    "name": "⏱️ Time Played",
                    "value": f"{stats.time_played.display_value} ({stats.time_played.format_percentile()})",
                    "inline": True,
                },
                {
                    "name": "🎯 Kills",
                    "value": f"{stats.kills.display_value} ({stats.kills.format_percentile()})",
                    "inline": True,
                },
                {
                    "name": "⚔️ K/D Ratio",
                    "value": f"{stats.kd_ratio.display_value} ({stats.kd_ratio.format_percentile()})",
                    "inline": True,
                },
            ],
            "footer": {
                "text": f"Player ID: {stats.player_id}",
            },
            "timestamp": datetime.now(UTC).isoformat(),
        }

    def post_player_stats(self, stats: PlayerStats) -> None:
        """
        Post player stats to Discord webhook.

        Args:
            stats: PlayerStats object to post

        Raises:
            DiscordWebhookError: If posting to Discord fails after retries
        """
        embed = self._create_embed(stats)
        payload = {
            "embeds": [embed],
        }

        logger.info(f"Posting stats for {stats.display_name} to Discord")

        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(self.webhook_url, json=payload)
                    response.raise_for_status()

                logger.info(f"Successfully posted stats for {stats.display_name} to Discord")
                return

            except httpx.HTTPStatusError as e:
                last_error = e
                logger.warning(
                    f"HTTP error posting to Discord (attempt {attempt}/{self.max_retries}): "
                    f"{e.response.status_code}"
                )

                # Don't retry on client errors (4xx) except 429 (rate limit)
                if 400 <= e.response.status_code < 500 and e.response.status_code != 429:
                    raise DiscordWebhookError(
                        f"Discord webhook error: HTTP {e.response.status_code}"
                    ) from e

            except httpx.RequestError as e:
                last_error = e
                logger.warning(
                    f"Request error posting to Discord (attempt {attempt}/{self.max_retries}): {e}"
                )

            # Wait before retrying (except on last attempt)
            if attempt < self.max_retries:
                import time

                time.sleep(1 * attempt)  # Exponential backoff: 1s, 2s, 3s

        # All retries exhausted
        raise DiscordWebhookError(
            f"Failed to post to Discord after {self.max_retries} attempts"
        ) from last_error
