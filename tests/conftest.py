"""Pytest configuration and shared fixtures."""

import pytest

from tracker_gg.models import PlayerStats, StatValue


@pytest.fixture
def sample_stat_value():
    """Create a sample StatValue for testing."""
    return StatValue(value=100, percentile=95.5, display_value="100")


@pytest.fixture
def sample_player_stats():
    """Create sample PlayerStats for testing."""
    return PlayerStats(
        display_name="TestPlayer",
        player_id="123456",
        matches_won=StatValue(value=50, percentile=99.0, display_value="50"),
        matches_lost=StatValue(value=25, percentile=95.0, display_value="25"),
        time_played=StatValue(value=10000, percentile=98.0, display_value="2h 46m"),
        kills=StatValue(value=1500, percentile=97.5, display_value="1,500"),
        kd_ratio=StatValue(value=2.5, percentile=99.5, display_value="2.50"),
    )


@pytest.fixture
def sample_tracker_api_response():
    """Sample API response from Tracker.gg."""
    return {
        "data": {
            "platformInfo": {"platformUserHandle": "TestPlayer123"},
            "segments": [
                {
                    "type": "overview",
                    "stats": {
                        "matchesWon": {"value": 100, "percentile": 95.0, "displayValue": "100"},
                        "matchesLost": {"value": 50, "percentile": 90.0, "displayValue": "50"},
                        "timePlayed": {
                            "value": 36000,
                            "percentile": 98.0,
                            "displayValue": "10h 0m",
                        },
                        "kills": {"value": 2000, "percentile": 97.0, "displayValue": "2,000"},
                        "kdRatio": {"value": 3.5, "percentile": 99.0, "displayValue": "3.50"},
                    },
                }
            ],
        }
    }
