# Tracker.gg Discord Webhook Integration

A Python application that fetches Battlefield 6 player statistics from the Tracker.gg API and posts formatted stats to Discord via webhooks.

## Features

- Fetch BF6 player stats from Tracker.gg API
- Extract key metrics: matches won/lost, time played, kills, K/D ratio
- Format percentile rankings as "Top X%"
- Post formatted embeds to Discord webhooks
- Support multiple player profiles with error handling and rate limiting

## Requirements

- Python 3.13+
- uv package manager

## Installation

```bash
# Install dependencies
uv sync
```

## Configuration

### Option 1: Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_WEBHOOK_ID/YOUR_WEBHOOK_TOKEN
PLAYER_PROFILES=3018523426,1234567890
```

### Option 2: Players File

Create a `players.txt` file:

```bash
cp players.txt.example players.txt
```

Add player IDs (one per line):

```
3018523426
1234567890
9876543210
```

### Option 3: Command Line Arguments

Pass player IDs directly via CLI:

```bash
uv run tracker-gg --players 3018523426 1234567890
```

## Usage

### Basic Usage

Using `.env` file:
```bash
uv run tracker-gg
```

### Using Players File

```bash
uv run tracker-gg --players-file players.txt
```

### Using Command Line Arguments

```bash
uv run tracker-gg --players 3018523426 1234567890 9876543210
```

### Advanced Options

```bash
# Custom delay between requests (default: 1.0 seconds)
uv run tracker-gg --delay 2.0

# Custom environment file
uv run tracker-gg --env-file .env.production

# Enable debug logging
uv run tracker-gg --log-level DEBUG

# Combine options
uv run tracker-gg --players-file players.txt --delay 1.5 --log-level INFO
```

## Getting Player IDs

Player IDs are the numeric identifiers used in Tracker.gg URLs:

```
https://api.tracker.gg/api/v2/bf6/standard/profile/ign/{PLAYER_ID}
```

For example, in the URL:
```
https://api.tracker.gg/api/v2/bf6/standard/profile/ign/3018523426
```

The player ID is: `3018523426`

## Discord Webhook Setup

1. Go to your Discord server settings
2. Navigate to **Integrations** > **Webhooks**
3. Click **New Webhook** or edit an existing one
4. Copy the webhook URL
5. Add it to your `.env` file as `DISCORD_WEBHOOK_URL`

## Configuration Options

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DISCORD_WEBHOOK_URL` | Yes | - | Discord webhook URL |
| `PLAYER_PROFILES` | Yes* | - | Comma-separated player IDs |
| `TRACKER_API_KEY` | No | - | Tracker.gg API key (if required) |
| `REQUEST_DELAY` | No | 1.0 | Delay between API requests (seconds) |
| `LOG_LEVEL` | No | INFO | Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL) |

*Required unless provided via `--players` or `--players-file`

## Output Format

The bot posts Discord embeds with the following stats:

- Matches Won (with percentile)
- Matches Lost (with percentile)
- Win Rate (calculated)
- Time Played (with percentile)
- Kills (with percentile)
- K/D Ratio (with percentile)

Each stat shows both the value and the player's ranking formatted as "Top X%".

## Error Handling

- **API Failures**: Continues processing remaining players if one fails
- **Rate Limiting**: Respects both Tracker.gg and Discord API limits
- **Retries**: Automatically retries failed Discord posts up to 3 times
- **Logging**: Detailed logs for debugging issues

## Development

See [CLAUDE.md](CLAUDE.md) for development setup and architecture details.

For detailed requirements and implementation phases, see [docs/prd-discord-webhook.md](docs/prd-discord-webhook.md).

## License

MIT
