"""Tests for Tracker.gg API client."""

from unittest.mock import MagicMock, Mock, patch

import pytest

from tracker_gg.models import StatValue
from tracker_gg.tracker_api import TrackerAPIClient, TrackerAPIError


class TestTrackerAPIClient:
    """Tests for TrackerAPIClient class."""

    def test_client_initialization_without_api_key(self):
        """Test initializing client without API key."""
        client = TrackerAPIClient()
        assert client.api_key is None
        assert client.timeout == 10.0
        assert client.headers == {}

    def test_client_initialization_with_api_key(self):
        """Test initializing client with API key."""
        client = TrackerAPIClient(api_key="test_key")
        assert client.api_key == "test_key"
        assert client.headers["Authorization"] == "Bearer test_key"

    def test_client_initialization_custom_timeout(self):
        """Test initializing client with custom timeout."""
        client = TrackerAPIClient(timeout=20.0)
        assert client.timeout == 20.0

    def test_extract_stat_valid(self):
        """Test extracting a valid stat."""
        client = TrackerAPIClient()
        stats = {
            "kills": {
                "value": 1500,
                "percentile": 95.5,
                "displayValue": "1,500",
            }
        }
        result = client._extract_stat(stats, "kills")
        assert isinstance(result, StatValue)
        assert result.value == 1500
        assert result.percentile == 95.5
        assert result.display_value == "1,500"

    def test_extract_stat_missing(self):
        """Test extracting a missing stat."""
        client = TrackerAPIClient()
        stats = {}
        result = client._extract_stat(stats, "kills")
        assert result.value == "N/A"
        assert result.percentile is None
        assert result.display_value == "N/A"

    def test_extract_stat_missing_percentile(self):
        """Test extracting a stat without percentile."""
        client = TrackerAPIClient()
        stats = {
            "kills": {
                "value": 1500,
                "displayValue": "1,500",
            }
        }
        result = client._extract_stat(stats, "kills")
        assert result.value == 1500
        assert result.percentile is None
        assert result.display_value == "1,500"

    def test_extract_stat_missing_display_value(self):
        """Test extracting a stat without displayValue."""
        client = TrackerAPIClient()
        stats = {
            "kills": {
                "value": 1500,
                "percentile": 95.5,
            }
        }
        result = client._extract_stat(stats, "kills")
        assert result.value == 1500
        assert result.percentile == 95.5
        assert result.display_value == "1500"

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_success(self, mock_create_scraper, sample_tracker_api_response):
        """Test successfully fetching player stats."""
        # Mock the scraper
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = sample_tracker_api_response
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        stats = client.fetch_player_stats("test_player")

        assert stats.display_name == "TestPlayer123"
        assert stats.player_id == "test_player"
        assert stats.matches_won.value == 100
        assert stats.matches_won.percentile == 95.0
        assert stats.matches_lost.value == 50
        assert stats.time_played.value == 36000
        assert stats.kills.value == 2000
        assert stats.kd_ratio.value == 3.5

        # Verify the API was called correctly
        mock_scraper.get.assert_called_once()
        call_args = mock_scraper.get.call_args
        assert "test_player" in call_args[0][0]

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_with_api_key(
        self, mock_create_scraper, sample_tracker_api_response
    ):
        """Test fetching player stats with API key."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = sample_tracker_api_response
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient(api_key="test_key")
        client.fetch_player_stats("test_player")

        # Verify headers were passed
        call_kwargs = mock_scraper.get.call_args[1]
        assert "headers" in call_kwargs
        assert call_kwargs["headers"]["Authorization"] == "Bearer test_key"

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_http_error(self, mock_create_scraper):
        """Test handling HTTP errors."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.status_code = 404
        mock_error = Exception("HTTP Error")
        mock_error.response = mock_response
        mock_scraper.get.side_effect = mock_error
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        with pytest.raises(TrackerAPIError, match="Failed to fetch player test_player: HTTP 404"):
            client.fetch_player_stats("test_player")

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_json_error(self, mock_create_scraper):
        """Test handling JSON decode errors."""
        mock_scraper = MagicMock()
        mock_scraper.get.side_effect = ValueError("Invalid JSON")
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        with pytest.raises(TrackerAPIError, match="Invalid JSON response for player test_player"):
            client.fetch_player_stats("test_player")

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_request_error(self, mock_create_scraper):
        """Test handling general request errors."""
        mock_scraper = MagicMock()
        mock_scraper.get.side_effect = Exception("Connection error")
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        with pytest.raises(TrackerAPIError, match="Failed to fetch player test_player"):
            client.fetch_player_stats("test_player")

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_missing_overview_segment(self, mock_create_scraper):
        """Test handling missing overview segment."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": {
                "platformInfo": {"platformUserHandle": "TestPlayer"},
                "segments": [
                    {"type": "weapon", "stats": {}},
                    {"type": "vehicle", "stats": {}},
                ],
            }
        }
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        with pytest.raises(TrackerAPIError, match="No overview segment found"):
            client.fetch_player_stats("test_player")

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_missing_fields(self, mock_create_scraper):
        """Test handling missing required fields in response."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": {
                # Missing platformInfo
                "segments": [{"type": "overview", "stats": {}}],
            }
        }
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        with pytest.raises(TrackerAPIError, match="Invalid API response structure"):
            client.fetch_player_stats("test_player")

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_partial_stats(self, mock_create_scraper):
        """Test fetching player stats with some missing stats."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": {
                "platformInfo": {"platformUserHandle": "TestPlayer"},
                "segments": [
                    {
                        "type": "overview",
                        "stats": {
                            "matchesWon": {"value": 100, "percentile": 95.0, "displayValue": "100"},
                            # Missing other stats
                        },
                    }
                ],
            }
        }
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        stats = client.fetch_player_stats("test_player")

        assert stats.matches_won.value == 100
        assert stats.matches_lost.value == "N/A"
        assert stats.time_played.value == "N/A"
        assert stats.kills.value == "N/A"
        assert stats.kd_ratio.value == "N/A"

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_url_construction(
        self, mock_create_scraper, sample_tracker_api_response
    ):
        """Test that the API URL is constructed correctly."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = sample_tracker_api_response
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient()
        client.fetch_player_stats("TestPlayer123")

        # Verify the correct URL was called
        call_args = mock_scraper.get.call_args[0]
        expected_url = f"{client.BASE_URL}/TestPlayer123"
        assert call_args[0] == expected_url

    @patch("cloudscraper.create_scraper")
    def test_fetch_player_stats_timeout(self, mock_create_scraper, sample_tracker_api_response):
        """Test that timeout is passed to the request."""
        mock_scraper = MagicMock()
        mock_response = Mock()
        mock_response.json.return_value = sample_tracker_api_response
        mock_scraper.get.return_value = mock_response
        mock_create_scraper.return_value = mock_scraper

        client = TrackerAPIClient(timeout=15.0)
        client.fetch_player_stats("test_player")

        # Verify timeout was passed
        call_kwargs = mock_scraper.get.call_args[1]
        assert call_kwargs["timeout"] == 15.0
