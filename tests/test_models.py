"""Tests for data models."""

from tracker_gg.models import PlayerStats, StatValue


class TestStatValue:
    """Tests for StatValue class."""

    def test_stat_value_creation(self):
        """Test creating a StatValue with all fields."""
        stat = StatValue(value=100, percentile=95.5, display_value="100")
        assert stat.value == 100
        assert stat.percentile == 95.5
        assert stat.display_value == "100"

    def test_stat_value_optional_fields(self):
        """Test StatValue with optional fields."""
        stat = StatValue(value=50)
        assert stat.value == 50
        assert stat.percentile is None
        assert stat.display_value is None

    def test_format_percentile_integer(self):
        """Test formatting percentile as integer when it divides evenly."""
        stat = StatValue(value=100, percentile=99.0)
        assert stat.format_percentile() == "Top 1%"

    def test_format_percentile_decimal(self):
        """Test formatting percentile with decimal places."""
        stat = StatValue(value=100, percentile=95.5)
        assert stat.format_percentile() == "Top 4.5%"

    def test_format_percentile_none(self):
        """Test formatting percentile when it's None."""
        stat = StatValue(value=100, percentile=None)
        assert stat.format_percentile() == "N/A"

    def test_format_percentile_zero(self):
        """Test formatting percentile of 0 (Top 100%)."""
        stat = StatValue(value=100, percentile=0.0)
        assert stat.format_percentile() == "Top 100%"

    def test_format_percentile_hundred(self):
        """Test formatting percentile of 100 (Top 0%)."""
        stat = StatValue(value=100, percentile=100.0)
        assert stat.format_percentile() == "Top 0%"

    def test_format_percentile_rounding(self):
        """Test percentile rounding behavior."""
        stat = StatValue(value=100, percentile=95.75)
        result = stat.format_percentile()
        # Should round to 1 decimal: 100 - 95.75 = 4.25, rounded to 4.2 or 4.3
        assert "Top 4." in result


class TestPlayerStats:
    """Tests for PlayerStats class."""

    def test_player_stats_creation(self, sample_player_stats):
        """Test creating PlayerStats object."""
        stats = sample_player_stats
        assert stats.display_name == "TestPlayer"
        assert stats.player_id == "123456"
        assert stats.matches_won.value == 50
        assert stats.matches_lost.value == 25

    def test_total_matches(self, sample_player_stats):
        """Test calculating total matches."""
        stats = sample_player_stats
        assert stats.total_matches == 75  # 50 won + 25 lost

    def test_total_matches_with_zero(self):
        """Test total matches when both are zero."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value=0),
            matches_lost=StatValue(value=0),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        assert stats.total_matches == 0

    def test_win_rate(self, sample_player_stats):
        """Test calculating win rate percentage."""
        stats = sample_player_stats
        expected_win_rate = (50 / 75) * 100  # 66.666...%
        assert abs(stats.win_rate - expected_win_rate) < 0.01

    def test_win_rate_zero_matches(self):
        """Test win rate when no matches played."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value=0),
            matches_lost=StatValue(value=0),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        assert stats.win_rate == 0.0

    def test_win_rate_all_wins(self):
        """Test win rate when all matches are wins."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value=100),
            matches_lost=StatValue(value=0),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        assert stats.win_rate == 100.0

    def test_win_rate_all_losses(self):
        """Test win rate when all matches are losses."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value=0),
            matches_lost=StatValue(value=50),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        assert stats.win_rate == 0.0

    def test_player_stats_with_na_values(self):
        """Test PlayerStats with N/A stat values."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value="N/A", percentile=None, display_value="N/A"),
            matches_lost=StatValue(value="N/A", percentile=None, display_value="N/A"),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        # When values are strings, total_matches should be 0
        assert stats.total_matches == 0
        assert stats.win_rate == 0.0

    def test_player_stats_with_float_values(self):
        """Test PlayerStats with float values for matches."""
        stats = PlayerStats(
            display_name="Test",
            player_id="123",
            matches_won=StatValue(value=50.0),
            matches_lost=StatValue(value=25.0),
            time_played=StatValue(value=0),
            kills=StatValue(value=0),
            kd_ratio=StatValue(value=0),
        )
        assert stats.total_matches == 75
        assert abs(stats.win_rate - 66.67) < 0.1
