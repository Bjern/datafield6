"""Tests for configuration management."""

import os
import tempfile
from unittest.mock import patch

import pytest

from tracker_gg.config import Config, load_config


class TestConfig:
    """Tests for Config dataclass."""

    def test_valid_config(self):
        """Test creating a valid Config object."""
        config = Config(
            discord_webhook_url="https://discord.com/api/webhooks/123/abc",
            player_profiles=["player1", "player2"],
            tracker_api_key="test_key",
            request_delay=2.0,
            log_level="DEBUG",
        )
        assert config.discord_webhook_url == "https://discord.com/api/webhooks/123/abc"
        assert config.player_profiles == ["player1", "player2"]
        assert config.tracker_api_key == "test_key"
        assert config.request_delay == 2.0
        assert config.log_level == "DEBUG"

    def test_config_missing_webhook_url(self):
        """Test Config validation fails without webhook URL."""
        with pytest.raises(ValueError, match="DISCORD_WEBHOOK_URL is required"):
            Config(
                discord_webhook_url="",
                player_profiles=["player1"],
            )

    def test_config_missing_player_profiles(self):
        """Test Config validation fails without player profiles."""
        with pytest.raises(ValueError, match="At least one player profile is required"):
            Config(
                discord_webhook_url="https://discord.com/api/webhooks/123/abc",
                player_profiles=[],
            )

    def test_config_invalid_webhook_url_format(self):
        """Test Config validation fails with invalid webhook URL."""
        with pytest.raises(ValueError, match="Invalid Discord webhook URL format"):
            Config(
                discord_webhook_url="https://example.com/webhook",
                player_profiles=["player1"],
            )

    def test_config_defaults(self):
        """Test Config default values."""
        config = Config(
            discord_webhook_url="https://discord.com/api/webhooks/123/abc",
            player_profiles=["player1"],
        )
        assert config.tracker_api_key is None
        assert config.request_delay == 1.0
        assert config.log_level == "INFO"


class TestLoadConfig:
    """Tests for load_config function."""

    def test_load_config_from_command_line(self, monkeypatch):
        """Test loading config from command-line arguments."""
        # Set environment variable for webhook URL
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")

        config = load_config(player_profiles=["player1", "player2"])
        assert config.discord_webhook_url == "https://discord.com/api/webhooks/123/abc"
        assert config.player_profiles == ["player1", "player2"]

    def test_load_config_from_players_file(self, monkeypatch):
        """Test loading player profiles from file."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")

        # Create temporary players file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("player1\n")
            f.write("player2\n")
            f.write("# This is a comment\n")
            f.write("player3\n")
            f.write("\n")  # Empty line
            temp_file = f.name

        try:
            config = load_config(players_file=temp_file)
            assert config.player_profiles == ["player1", "player2", "player3"]
        finally:
            os.unlink(temp_file)

    def test_load_config_from_env_variable(self, monkeypatch):
        """Test loading player profiles from environment variable."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("PLAYER_PROFILES", "player1,player2,player3")

        config = load_config()
        assert config.player_profiles == ["player1", "player2", "player3"]

    def test_load_config_priority_command_line(self, monkeypatch):
        """Test that command-line arguments take priority."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("PLAYER_PROFILES", "env_player")

        # Command-line should override environment variable
        config = load_config(player_profiles=["cli_player"])
        assert config.player_profiles == ["cli_player"]

    def test_load_config_priority_file_over_env(self, monkeypatch):
        """Test that players file takes priority over env variable."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("PLAYER_PROFILES", "env_player")

        # Create temporary players file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("file_player\n")
            temp_file = f.name

        try:
            config = load_config(players_file=temp_file)
            assert config.player_profiles == ["file_player"]
        finally:
            os.unlink(temp_file)

    def test_load_config_with_env_file(self, monkeypatch):
        """Test loading config from specific .env file."""
        # Clear any existing environment variables
        monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
        monkeypatch.delenv("TRACKER_API_KEY", raising=False)
        monkeypatch.delenv("REQUEST_DELAY", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        monkeypatch.delenv("PLAYER_PROFILES", raising=False)

        # Create temporary .env file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".env") as f:
            f.write("DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/456/xyz\n")
            f.write("TRACKER_API_KEY=test_api_key\n")
            f.write("REQUEST_DELAY=2.5\n")
            f.write("LOG_LEVEL=DEBUG\n")
            f.write("PLAYER_PROFILES=player1,player2\n")
            temp_env = f.name

        try:
            config = load_config(env_file=temp_env)
            assert config.discord_webhook_url == "https://discord.com/api/webhooks/456/xyz"
            assert config.tracker_api_key == "test_api_key"
            assert config.request_delay == 2.5
            assert config.log_level == "DEBUG"
            assert config.player_profiles == ["player1", "player2"]
        finally:
            os.unlink(temp_env)

    def test_load_config_invalid_env_file(self):
        """Test error when specified env file doesn't exist."""
        with pytest.raises(FileNotFoundError, match="Environment file not found"):
            load_config(env_file="nonexistent.env")

    def test_load_config_invalid_players_file(self, monkeypatch):
        """Test error when specified players file doesn't exist."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")

        with pytest.raises(FileNotFoundError, match="Players file not found"):
            load_config(players_file="nonexistent.txt")

    def test_load_config_missing_webhook_url(self, monkeypatch):
        """Test error when webhook URL is not provided."""
        # Clear environment variables
        monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
        # Mock load_dotenv to prevent loading from .env file
        with (
            patch("tracker_gg.config.load_dotenv"),
            pytest.raises(ValueError, match="DISCORD_WEBHOOK_URL is required"),
        ):
            load_config(player_profiles=["player1"])

    def test_load_config_missing_player_profiles(self, monkeypatch):
        """Test error when no player profiles are provided."""
        # Clear player profiles from environment
        monkeypatch.delenv("PLAYER_PROFILES", raising=False)
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")

        # Mock load_dotenv to prevent loading from .env file
        with (
            patch("tracker_gg.config.load_dotenv"),
            pytest.raises(ValueError, match="At least one player profile is required"),
        ):
            load_config()

    def test_load_config_invalid_delay_format(self, monkeypatch):
        """Test handling of invalid REQUEST_DELAY format."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("REQUEST_DELAY", "invalid")
        monkeypatch.setenv("PLAYER_PROFILES", "player1")

        config = load_config()
        # Should fall back to default delay of 1.0
        assert config.request_delay == 1.0

    def test_load_config_whitespace_handling(self, monkeypatch):
        """Test that whitespace is properly handled in player profiles."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("PLAYER_PROFILES", " player1 , player2 , , player3 ")

        config = load_config()
        assert config.player_profiles == ["player1", "player2", "player3"]

    def test_load_config_log_level_case_insensitive(self, monkeypatch):
        """Test that log level is converted to uppercase."""
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
        monkeypatch.setenv("LOG_LEVEL", "debug")
        monkeypatch.setenv("PLAYER_PROFILES", "player1")

        config = load_config()
        assert config.log_level == "DEBUG"
