"""Tracker.gg Discord Webhook Integration."""

import argparse
import logging
import sys
import time

from .config import load_config
from .discord_webhook import DiscordWebhookClient, DiscordWebhookError
from .tracker_api import TrackerAPIClient, TrackerAPIError

logger = logging.getLogger(__name__)


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Fetch Battlefield 6 player stats from Tracker.gg and post to Discord webhook"
    )

    parser.add_argument(
        "--players",
        nargs="+",
        help="Player profile IDs to fetch stats for",
    )

    parser.add_argument(
        "--players-file",
        type=str,
        help="Path to file containing player profile IDs (one per line)",
    )

    parser.add_argument(
        "--env-file",
        type=str,
        help="Path to .env file (defaults to .env in current directory)",
    )

    parser.add_argument(
        "--delay",
        type=float,
        help="Delay between API requests in seconds (default: 1.0)",
    )

    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)",
    )

    return parser.parse_args()


def process_players(
    tracker_client: TrackerAPIClient,
    discord_client: DiscordWebhookClient,
    player_profiles: list[str],
    delay: float = 1.0,
) -> tuple[int, int]:
    """
    Process multiple player profiles.

    Args:
        tracker_client: Tracker.gg API client
        discord_client: Discord webhook client
        player_profiles: List of player profile IDs
        delay: Delay between API requests in seconds

    Returns:
        Tuple of (successful_count, failed_count)
    """
    successful = 0
    failed = 0
    total = len(player_profiles)

    for i, player_id in enumerate(player_profiles, 1):
        logger.info(f"Processing player {i}/{total}: {player_id}")

        try:
            # Fetch player stats
            stats = tracker_client.fetch_player_stats(player_id)

            # Post to Discord
            discord_client.post_player_stats(stats)

            successful += 1

        except TrackerAPIError as e:
            logger.error(f"Failed to fetch stats for player {player_id}: {e}")
            failed += 1

        except DiscordWebhookError as e:
            logger.error(f"Failed to post stats for player {player_id} to Discord: {e}")
            failed += 1

        except Exception as e:
            logger.error(f"Unexpected error processing player {player_id}: {e}", exc_info=True)
            failed += 1

        # Add delay between requests (except after last player)
        if i < total and delay > 0:
            time.sleep(delay)

    return successful, failed


def main() -> None:
    """Main entry point for the application."""
    args = parse_arguments()

    # Setup logging first (before loading config)
    log_level = args.log_level or "INFO"
    setup_logging(log_level)

    logger.info("Starting Tracker.gg Discord webhook integration")

    try:
        # Load configuration
        config = load_config(
            env_file=args.env_file,
            players_file=args.players_file,
            player_profiles=args.players,
        )

        # Override delay if specified on command line
        if args.delay is not None:
            config.request_delay = args.delay

        # Override log level if specified on command line
        if args.log_level:
            config.log_level = args.log_level
            setup_logging(config.log_level)

        logger.info(f"Loaded configuration with {len(config.player_profiles)} player(s)")

        # Initialize clients
        tracker_client = TrackerAPIClient(api_key=config.tracker_api_key)
        discord_client = DiscordWebhookClient(webhook_url=config.discord_webhook_url)

        # Process players
        successful, failed = process_players(
            tracker_client=tracker_client,
            discord_client=discord_client,
            player_profiles=config.player_profiles,
            delay=config.request_delay,
        )

        # Summary
        total = successful + failed
        logger.info(
            f"Processing complete: {successful}/{total} successful, {failed}/{total} failed"
        )

        if failed > 0:
            sys.exit(1)

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(130)

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)
