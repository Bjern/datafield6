"""Tracker.gg API client."""

import logging

import cloudscraper

from .models import PlayerStats, StatValue

logger = logging.getLogger(__name__)


class TrackerAPIError(Exception):
    """Exception raised for Tracker.gg API errors."""

    pass


class TrackerAPIClient:
    """Client for fetching player stats from Tracker.gg API."""

    BASE_URL = "https://api.tracker.gg/api/v2/bf6/standard/profile/ign"

    def __init__(self, api_key: str | None = None, timeout: float = 10.0):
        """
        Initialize the Tracker.gg API client.

        Args:
            api_key: Optional API key for authentication
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.timeout = timeout
        # Cloudscraper automatically handles browser-like headers
        # Only add custom headers if needed
        self.headers = {}
        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"

    def _extract_stat(self, stats: dict, stat_name: str) -> StatValue:
        """
        Extract a stat value and percentile from the stats dictionary.

        Args:
            stats: Dictionary containing all stats
            stat_name: Name of the stat to extract

        Returns:
            StatValue with value, percentile, and display value
        """
        stat_data = stats.get(stat_name)
        if not stat_data:
            return StatValue(value="N/A", percentile=None, display_value="N/A")

        value = stat_data.get("value", "N/A")
        percentile = stat_data.get("percentile")
        display_value = stat_data.get("displayValue", str(value))

        return StatValue(value=value, percentile=percentile, display_value=display_value)

    def fetch_player_stats(self, player_id: str) -> PlayerStats:
        """
        Fetch player statistics from Tracker.gg API.

        Args:
            player_id: The player ID to fetch stats for

        Returns:
            PlayerStats object containing player data

        Raises:
            TrackerAPIError: If the API request fails or data is invalid
        """
        url = f"{self.BASE_URL}/{player_id}"
        logger.info(f"Fetching stats for player: {player_id}")

        try:
            scraper = cloudscraper.create_scraper(
                browser={"browser": "chrome", "platform": "windows", "desktop": True}
            )
            # Only pass headers if we have custom ones (e.g., Authorization)
            if self.headers:
                response = scraper.get(url, headers=self.headers, timeout=self.timeout)
            else:
                response = scraper.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

        except Exception as e:
            # Check if it's an HTTP error
            if hasattr(e, "response") and hasattr(e.response, "status_code"):
                logger.error(f"HTTP error fetching player {player_id}: {e.response.status_code}")
                raise TrackerAPIError(
                    f"Failed to fetch player {player_id}: HTTP {e.response.status_code}"
                ) from e
            # Check if it's a JSON decode error
            if isinstance(e, ValueError):
                logger.error(f"JSON decode error for player {player_id}: {e}")
                raise TrackerAPIError(f"Invalid JSON response for player {player_id}") from e
            # General request error
            logger.error(f"Request error fetching player {player_id}: {e}")
            raise TrackerAPIError(f"Failed to fetch player {player_id}: {e}") from e

        try:
            # Extract display name
            display_name = data["data"]["platformInfo"]["platformUserHandle"]

            # Find overview segment
            segments = data["data"]["segments"]
            overview_segment = None
            for segment in segments:
                if segment.get("type") == "overview":
                    overview_segment = segment
                    break

            if not overview_segment:
                raise TrackerAPIError(f"No overview segment found for player {player_id}")

            stats = overview_segment["stats"]

            # Extract required stats
            player_stats = PlayerStats(
                display_name=display_name,
                player_id=player_id,
                matches_won=self._extract_stat(stats, "matchesWon"),
                matches_lost=self._extract_stat(stats, "matchesLost"),
                time_played=self._extract_stat(stats, "timePlayed"),
                kills=self._extract_stat(stats, "kills"),
                kd_ratio=self._extract_stat(stats, "kdRatio"),
            )

            logger.info(f"Successfully fetched stats for {display_name}")
            return player_stats

        except KeyError as e:
            logger.error(f"Missing expected field in API response for player {player_id}: {e}")
            raise TrackerAPIError(
                f"Invalid API response structure for player {player_id}: missing {e}"
            ) from e
