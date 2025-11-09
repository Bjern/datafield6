"""Configuration management."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Config:
    """Application configuration."""

    discord_webhook_url: str
    player_profiles: list[str]
    tracker_api_key: str | None = None
    request_delay: float = 1.0
    log_level: str = "INFO"

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        if not self.discord_webhook_url:
            raise ValueError("DISCORD_WEBHOOK_URL is required")

        if not self.player_profiles:
            raise ValueError("At least one player profile is required")

        if not self.discord_webhook_url.startswith("https://discord.com/api/webhooks/"):
            raise ValueError("Invalid Discord webhook URL format")


def load_config(
    env_file: str | None = None,
    players_file: str | None = None,
    player_profiles: list[str] | None = None,
) -> Config:
    """
    Load configuration from environment variables and files.

    Priority order:
    1. Command-line arguments (player_profiles parameter)
    2. Players file (players_file parameter)
    3. Environment variables

    Args:
        env_file: Path to .env file (defaults to .env in current directory)
        players_file: Path to file containing player profiles (one per line)
        player_profiles: List of player profiles from command line

    Returns:
        Config object

    Raises:
        ValueError: If required configuration is missing
        FileNotFoundError: If specified files don't exist
    """
    # Load environment variables
    if env_file:
        env_path = Path(env_file)
        if not env_path.exists():
            raise FileNotFoundError(f"Environment file not found: {env_file}")
        load_dotenv(env_path)
    else:
        # Try to load .env from current directory
        load_dotenv()

    # Get Discord webhook URL
    discord_webhook_url = os.getenv("DISCORD_WEBHOOK_URL", "")

    # Get Tracker API key (optional)
    tracker_api_key = os.getenv("TRACKER_API_KEY")

    # Get request delay
    try:
        request_delay = float(os.getenv("REQUEST_DELAY", "1.0"))
    except ValueError:
        request_delay = 1.0

    # Get log level
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    # Load player profiles
    profiles: list[str] = []

    # Priority 1: Command-line arguments
    if player_profiles:
        profiles = player_profiles
    # Priority 2: Players file
    elif players_file:
        profiles_path = Path(players_file)
        if not profiles_path.exists():
            raise FileNotFoundError(f"Players file not found: {players_file}")
        with profiles_path.open() as f:
            profiles = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    # Priority 3: Environment variable
    else:
        profiles_env = os.getenv("PLAYER_PROFILES", "")
        if profiles_env:
            profiles = [p.strip() for p in profiles_env.split(",") if p.strip()]

    return Config(
        discord_webhook_url=discord_webhook_url,
        player_profiles=profiles,
        tracker_api_key=tracker_api_key,
        request_delay=request_delay,
        log_level=log_level,
    )
