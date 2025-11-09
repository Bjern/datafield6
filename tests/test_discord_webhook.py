"""Tests for Discord webhook client."""

from datetime import datetime
from unittest.mock import Mock, patch

import httpx
import pytest

from tracker_gg.discord_webhook import DiscordWebhookClient, DiscordWebhookError


class TestDiscordWebhookClient:
    """Tests for DiscordWebhookClient class."""

    def test_client_initialization(self):
        """Test initializing Discord webhook client."""
        client = DiscordWebhookClient(webhook_url="https://discord.com/api/webhooks/123/abc")
        assert client.webhook_url == "https://discord.com/api/webhooks/123/abc"
        assert client.timeout == 10.0
        assert client.max_retries == 3

    def test_client_initialization_custom_values(self):
        """Test initializing client with custom values."""
        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc",
            timeout=20.0,
            max_retries=5,
        )
        assert client.timeout == 20.0
        assert client.max_retries == 5

    def test_create_embed(self, sample_player_stats):
        """Test creating a Discord embed from player stats."""
        client = DiscordWebhookClient(webhook_url="https://discord.com/api/webhooks/123/abc")
        embed = client._create_embed(sample_player_stats)

        assert embed["title"] == "TestPlayer - BF6 Stats"
        assert embed["color"] == 3447003
        assert "timestamp" in embed
        assert embed["footer"]["text"] == "Player ID: 123456"

        # Check fields
        fields = embed["fields"]
        assert len(fields) == 6

        # Matches won
        assert fields[0]["name"] == "🏆 Matches Won"
        assert "50" in fields[0]["value"]
        assert "Top 1%" in fields[0]["value"]
        assert fields[0]["inline"] is True

        # Matches lost
        assert fields[1]["name"] == "💀 Matches Lost"
        assert "25" in fields[1]["value"]
        assert "Top 5%" in fields[1]["value"]

        # Win rate
        assert fields[2]["name"] == "📊 Win Rate"
        assert "%" in fields[2]["value"]

        # Time played
        assert fields[3]["name"] == "⏱️ Time Played"
        assert "2h 46m" in fields[3]["value"]

        # Kills
        assert fields[4]["name"] == "🎯 Kills"
        assert "1,500" in fields[4]["value"]

        # K/D ratio
        assert fields[5]["name"] == "⚔️ K/D Ratio"
        assert "2.50" in fields[5]["value"]

    def test_create_embed_timestamp_format(self, sample_player_stats):
        """Test that timestamp is in correct ISO format."""
        client = DiscordWebhookClient(webhook_url="https://discord.com/api/webhooks/123/abc")
        embed = client._create_embed(sample_player_stats)

        # Verify timestamp can be parsed
        timestamp = embed["timestamp"]
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        assert parsed.tzinfo is not None

    @patch("httpx.Client")
    def test_post_player_stats_success(self, mock_client_class, sample_player_stats):
        """Test successfully posting player stats to Discord."""
        # Mock the response
        mock_response = Mock()
        mock_response.raise_for_status = Mock()

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(webhook_url="https://discord.com/api/webhooks/123/abc")
        client.post_player_stats(sample_player_stats)

        # Verify the POST was called
        mock_client.post.assert_called_once()
        call_args = mock_client.post.call_args
        assert call_args[0][0] == "https://discord.com/api/webhooks/123/abc"

        # Verify the payload
        payload = call_args[1]["json"]
        assert "embeds" in payload
        assert len(payload["embeds"]) == 1

    @patch("httpx.Client")
    def test_post_player_stats_retry_on_server_error(self, mock_client_class, sample_player_stats):
        """Test retrying on server errors (5xx)."""
        mock_response = Mock()
        mock_response.status_code = 500

        mock_error = httpx.HTTPStatusError("Server Error", request=Mock(), response=mock_response)

        mock_client = Mock()
        mock_client.post.side_effect = mock_error
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", max_retries=3
        )

        with pytest.raises(DiscordWebhookError, match="Failed to post to Discord after 3 attempts"):
            client.post_player_stats(sample_player_stats)

        # Should have tried 3 times
        assert mock_client.post.call_count == 3

    @patch("httpx.Client")
    @patch("time.sleep")
    def test_post_player_stats_exponential_backoff(
        self, mock_sleep, mock_client_class, sample_player_stats
    ):
        """Test exponential backoff on retries."""
        mock_response = Mock()
        mock_response.status_code = 500

        mock_error = httpx.HTTPStatusError("Server Error", request=Mock(), response=mock_response)

        mock_client = Mock()
        mock_client.post.side_effect = mock_error
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", max_retries=3
        )

        with pytest.raises(DiscordWebhookError):
            client.post_player_stats(sample_player_stats)

        # Check backoff: 1s, 2s (no sleep after last attempt)
        assert mock_sleep.call_count == 2
        mock_sleep.assert_any_call(1)
        mock_sleep.assert_any_call(2)

    @patch("httpx.Client")
    def test_post_player_stats_no_retry_on_client_error(
        self, mock_client_class, sample_player_stats
    ):
        """Test that client errors (4xx except 429) are not retried."""
        mock_response = Mock()
        mock_response.status_code = 400

        mock_error = httpx.HTTPStatusError("Bad Request", request=Mock(), response=mock_response)

        mock_client = Mock()
        mock_client.post.side_effect = mock_error
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(webhook_url="https://discord.com/api/webhooks/123/abc")

        with pytest.raises(DiscordWebhookError, match="Discord webhook error: HTTP 400"):
            client.post_player_stats(sample_player_stats)

        # Should only try once (no retries)
        assert mock_client.post.call_count == 1

    @patch("httpx.Client")
    def test_post_player_stats_retry_on_rate_limit(self, mock_client_class, sample_player_stats):
        """Test that rate limit errors (429) are retried."""
        mock_response = Mock()
        mock_response.status_code = 429

        mock_error = httpx.HTTPStatusError(
            "Too Many Requests", request=Mock(), response=mock_response
        )

        mock_client = Mock()
        mock_client.post.side_effect = mock_error
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", max_retries=3
        )

        with pytest.raises(DiscordWebhookError, match="Failed to post to Discord after 3 attempts"):
            client.post_player_stats(sample_player_stats)

        # Should retry on 429
        assert mock_client.post.call_count == 3

    @patch("httpx.Client")
    def test_post_player_stats_request_error(self, mock_client_class, sample_player_stats):
        """Test handling request errors (network issues, etc.)."""
        mock_error = httpx.RequestError("Connection failed", request=Mock())

        mock_client = Mock()
        mock_client.post.side_effect = mock_error
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", max_retries=3
        )

        with pytest.raises(DiscordWebhookError, match="Failed to post to Discord after 3 attempts"):
            client.post_player_stats(sample_player_stats)

        # Should have retried
        assert mock_client.post.call_count == 3

    @patch("httpx.Client")
    def test_post_player_stats_success_after_retry(self, mock_client_class, sample_player_stats):
        """Test successful post after initial failures."""
        mock_response_error = Mock()
        mock_response_error.status_code = 500

        mock_error = httpx.HTTPStatusError(
            "Server Error", request=Mock(), response=mock_response_error
        )

        mock_response_success = Mock()
        mock_response_success.raise_for_status = Mock()

        mock_client = Mock()
        # Fail twice, then succeed
        mock_client.post.side_effect = [mock_error, mock_error, mock_response_success]
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", max_retries=3
        )

        # Should succeed without raising exception
        client.post_player_stats(sample_player_stats)

        # Should have tried 3 times
        assert mock_client.post.call_count == 3

    @patch("httpx.Client")
    def test_post_player_stats_timeout_passed(self, mock_client_class, sample_player_stats):
        """Test that timeout is passed to httpx client."""
        mock_response = Mock()
        mock_response.raise_for_status = Mock()

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client.__enter__ = Mock(return_value=mock_client)
        mock_client.__exit__ = Mock(return_value=False)
        mock_client_class.return_value = mock_client

        client = DiscordWebhookClient(
            webhook_url="https://discord.com/api/webhooks/123/abc", timeout=15.0
        )
        client.post_player_stats(sample_player_stats)

        # Verify timeout was passed to Client constructor
        mock_client_class.assert_called_once_with(timeout=15.0)
