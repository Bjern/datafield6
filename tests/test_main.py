"""Tests for main application functions."""

from unittest.mock import Mock, patch

from tracker_gg import parse_arguments, process_players, setup_logging
from tracker_gg.discord_webhook import DiscordWebhookError
from tracker_gg.tracker_api import TrackerAPIError


class TestSetupLogging:
    """Tests for setup_logging function."""

    def test_setup_logging_default(self):
        """Test setting up logging with default level."""
        setup_logging()
        # If no exception, it worked

    def test_setup_logging_custom_level(self):
        """Test setting up logging with custom level."""
        setup_logging("DEBUG")
        # If no exception, it worked

    def test_setup_logging_all_levels(self):
        """Test all valid log levels."""
        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        for level in levels:
            setup_logging(level)


class TestParseArguments:
    """Tests for parse_arguments function."""

    def test_parse_arguments_no_args(self):
        """Test parsing with no arguments."""
        with patch("sys.argv", ["tracker-gg"]):
            args = parse_arguments()
            assert args.players is None
            assert args.players_file is None
            assert args.env_file is None
            assert args.delay is None
            assert args.log_level is None

    def test_parse_arguments_players(self):
        """Test parsing with --players argument."""
        with patch("sys.argv", ["tracker-gg", "--players", "player1", "player2"]):
            args = parse_arguments()
            assert args.players == ["player1", "player2"]

    def test_parse_arguments_players_file(self):
        """Test parsing with --players-file argument."""
        with patch("sys.argv", ["tracker-gg", "--players-file", "players.txt"]):
            args = parse_arguments()
            assert args.players_file == "players.txt"

    def test_parse_arguments_env_file(self):
        """Test parsing with --env-file argument."""
        with patch("sys.argv", ["tracker-gg", "--env-file", ".env.test"]):
            args = parse_arguments()
            assert args.env_file == ".env.test"

    def test_parse_arguments_delay(self):
        """Test parsing with --delay argument."""
        with patch("sys.argv", ["tracker-gg", "--delay", "2.5"]):
            args = parse_arguments()
            assert args.delay == 2.5

    def test_parse_arguments_log_level(self):
        """Test parsing with --log-level argument."""
        with patch("sys.argv", ["tracker-gg", "--log-level", "DEBUG"]):
            args = parse_arguments()
            assert args.log_level == "DEBUG"

    def test_parse_arguments_all_options(self):
        """Test parsing with all arguments."""
        with patch(
            "sys.argv",
            [
                "tracker-gg",
                "--players",
                "p1",
                "p2",
                "--players-file",
                "players.txt",
                "--env-file",
                ".env",
                "--delay",
                "1.5",
                "--log-level",
                "WARNING",
            ],
        ):
            args = parse_arguments()
            assert args.players == ["p1", "p2"]
            assert args.players_file == "players.txt"
            assert args.env_file == ".env"
            assert args.delay == 1.5
            assert args.log_level == "WARNING"


class TestProcessPlayers:
    """Tests for process_players function."""

    def test_process_players_all_success(self, sample_player_stats):
        """Test processing multiple players successfully."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.return_value = sample_player_stats

        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=0.0,  # No delay for testing
        )

        assert successful == 3
        assert failed == 0
        assert mock_tracker.fetch_player_stats.call_count == 3
        assert mock_discord.post_player_stats.call_count == 3

    def test_process_players_with_tracker_error(self, sample_player_stats):
        """Test processing with Tracker API errors."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.side_effect = [
            sample_player_stats,
            TrackerAPIError("Player not found"),
            sample_player_stats,
        ]

        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=0.0,
        )

        assert successful == 2
        assert failed == 1
        assert mock_tracker.fetch_player_stats.call_count == 3
        assert mock_discord.post_player_stats.call_count == 2

    def test_process_players_with_discord_error(self, sample_player_stats):
        """Test processing with Discord webhook errors."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.return_value = sample_player_stats

        mock_discord = Mock()
        mock_discord.post_player_stats.side_effect = [
            None,  # Success
            DiscordWebhookError("Webhook error"),
            None,  # Success
        ]

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=0.0,
        )

        assert successful == 2
        assert failed == 1

    def test_process_players_with_unexpected_error(self, sample_player_stats):
        """Test processing with unexpected errors."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.side_effect = [
            sample_player_stats,
            Exception("Unexpected error"),
            sample_player_stats,
        ]

        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=0.0,
        )

        assert successful == 2
        assert failed == 1

    def test_process_players_all_failures(self):
        """Test processing when all players fail."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.side_effect = TrackerAPIError("Error")

        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2"],
            delay=0.0,
        )

        assert successful == 0
        assert failed == 2

    def test_process_players_empty_list(self):
        """Test processing with empty player list."""
        mock_tracker = Mock()
        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=[],
            delay=0.0,
        )

        assert successful == 0
        assert failed == 0
        assert mock_tracker.fetch_player_stats.call_count == 0
        assert mock_discord.post_player_stats.call_count == 0

    @patch("time.sleep")
    def test_process_players_delay(self, mock_sleep, sample_player_stats):
        """Test that delay is applied between requests."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.return_value = sample_player_stats

        mock_discord = Mock()

        process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=1.5,
        )

        # Should sleep twice (between 3 players)
        assert mock_sleep.call_count == 2
        mock_sleep.assert_called_with(1.5)

    @patch("time.sleep")
    def test_process_players_no_delay_after_last(self, mock_sleep, sample_player_stats):
        """Test that no delay is applied after the last player."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.return_value = sample_player_stats

        mock_discord = Mock()

        process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1"],
            delay=1.0,
        )

        # Should not sleep after the last player
        mock_sleep.assert_not_called()

    @patch("time.sleep")
    def test_process_players_zero_delay(self, mock_sleep, sample_player_stats):
        """Test with zero delay."""
        mock_tracker = Mock()
        mock_tracker.fetch_player_stats.return_value = sample_player_stats

        mock_discord = Mock()

        process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2"],
            delay=0.0,
        )

        # Should not sleep with zero delay
        mock_sleep.assert_not_called()

    def test_process_players_continues_after_error(self, sample_player_stats):
        """Test that processing continues after individual player errors."""
        mock_tracker = Mock()
        # First player fails, rest succeed
        mock_tracker.fetch_player_stats.side_effect = [
            TrackerAPIError("Error"),
            sample_player_stats,
            sample_player_stats,
        ]

        mock_discord = Mock()

        successful, failed = process_players(
            tracker_client=mock_tracker,
            discord_client=mock_discord,
            player_profiles=["player1", "player2", "player3"],
            delay=0.0,
        )

        # Should have tried all three players
        assert mock_tracker.fetch_player_stats.call_count == 3
        assert successful == 2
        assert failed == 1
