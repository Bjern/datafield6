"""Data models for player statistics."""

from dataclasses import dataclass


@dataclass
class StatValue:
    """Represents a single stat with its value and percentile."""

    value: float | int | str
    percentile: float | None = None
    display_value: str | None = None

    def format_percentile(self) -> str:
        """Format percentile as 'Top X%'."""
        if self.percentile is None:
            return "N/A"
        top_percent = 100 - self.percentile
        # Round to 1 decimal place if needed, otherwise show as integer
        if top_percent % 1 == 0:
            return f"Top {int(top_percent)}%"
        return f"Top {top_percent:.1f}%"


@dataclass
class PlayerStats:
    """Player statistics from Tracker.gg."""

    display_name: str
    player_id: str
    matches_won: StatValue
    matches_lost: StatValue
    time_played: StatValue
    kills: StatValue
    kd_ratio: StatValue

    @property
    def total_matches(self) -> int:
        """Calculate total matches played."""
        won = int(self.matches_won.value) if isinstance(self.matches_won.value, (int, float)) else 0
        lost = (
            int(self.matches_lost.value) if isinstance(self.matches_lost.value, (int, float)) else 0
        )
        return won + lost

    @property
    def win_rate(self) -> float:
        """Calculate win rate percentage."""
        total = self.total_matches
        if total == 0:
            return 0.0
        won = int(self.matches_won.value) if isinstance(self.matches_won.value, (int, float)) else 0
        return (won / total) * 100
