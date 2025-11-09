# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python application that fetches Battlefield 6 player statistics from the Tracker.gg API and posts formatted stats to Discord via webhooks. The script supports batch processing of multiple player profiles and displays performance metrics with percentile rankings.

**Primary Features:**
- Fetch BF6 player stats from Tracker.gg API
- Extract key metrics: matches won/lost, time played, kills, K/D ratio
- Format percentile rankings as "Top X%"
- Post formatted embeds to Discord webhooks
- Support multiple player profiles with error handling and rate limiting

**Documentation:**
- Full requirements: `docs/prd-discord-webhook.md`

## Development Setup

This project uses `uv` as the package manager and requires Python 3.13+.

### Installation and Setup
```bash
# Install dependencies
uv sync

# Run the CLI tool
uv run tracker-gg

# Or use the Python module directly
uv run python -m tracker_gg
```

## Project Structure

- `src/tracker_gg/` - Main package source code
  - `__init__.py` - Contains the `main()` entry point for the CLI
- `pyproject.toml` - Project configuration using Hatchling build system

## Package Configuration

- **Build System**: Hatchling
- **Python Version**: >=3.13
- **Entry Point**: The `tracker-gg` command is registered as a console script pointing to `tracker_gg:main`

## Application Architecture

### Tracker.gg API Integration

**Endpoint Pattern:**
```
https://api.tracker.gg/api/v2/bf6/standard/profile/ign/{player_id}
```

**Data Extraction Path:**
- Player display name: `data.platformInfo.platformUserHandle`
- Stats location: `data.segments[0]` where `type == "overview"`
- Stats extracted: `stats.matchesWon`, `stats.matchesLost`, `stats.timePlayed`, `stats.kills`, `stats.kd`
- Each stat includes a `percentile` field for ranking

**Percentile Formatting:**
- Convert percentile to "Top X%" format where X = (100 - percentile)
- Example: percentile of 99.0 → "Top 1%"

### Discord Integration

Posts player stats as Discord embeds with formatted fields showing both stat values and percentile rankings.

**Required Environment Variables:**
- `DISCORD_WEBHOOK_URL` - Discord webhook endpoint (required)
- `TRACKER_API_KEY` - Tracker.gg API key if needed (optional)
- `PLAYER_PROFILES` - Comma-separated player IDs or use config file

### Configuration Options

1. Environment variables (.env file)
2. Config file (players.txt or config.json)
3. Command-line arguments

### Error Handling & Rate Limiting

- Continue processing on individual profile failures
- Implement rate limiting for both Tracker.gg and Discord APIs
- Discord webhook limit: 30 requests per minute
- Configurable delay between API requests (default: 1 second)

## Common Commands

```bash
# Install dependencies
uv sync

# Run the application (will be implemented)
uv run tracker-gg

# Run with specific player profiles
uv run tracker-gg --players 3018523426 1234567890

# Run with environment configuration
uv run tracker-gg

# Build the package
uv build
```

## Development Notes

**Expected Dependencies:**
- `httpx` or `requests` - HTTP client for API calls
- `python-dotenv` - Environment variable management from .env files

**Implementation Flow:**
1. Load configuration (webhook URL, player IDs)
2. For each player: fetch → parse → extract stats → format → post to Discord
3. Log all operations and handle errors gracefully
4. Complete with execution summary
