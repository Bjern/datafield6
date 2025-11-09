# PRD: Tracker.gg Discord Webhook Integration

## Overview

A Python script that fetches Battlefield 6 player statistics from the Tracker.gg API and posts formatted stats to a Discord webhook. The script will process multiple player profiles and send their performance metrics to a Discord channel.

## Objectives

- Automate the retrieval of BF6 player statistics from Tracker.gg API
- Format and post player stats to Discord via webhook
- Support batch processing of multiple player profiles
- Display stats with percentile rankings in a user-friendly format

## Functional Requirements

### 1. Player Data Retrieval

**API Endpoint Pattern:**
```
https://api.tracker.gg/api/v2/bf6/standard/profile/ign/{player_id}
```

**Data Location:**
- Navigate to `data.segments[0]` where `type == "overview"`
- Extract stats from the `stats` object

**Required Statistics:**
1. **Matches Won** - `stats.matchesWon`
2. **Matches Lost** - `stats.matchesLost`
3. **Time Played** - `stats.timePlayed`
4. **Kills** - `stats.kills`
5. **K/D Ratio** - `stats.kd`

**Player Display Name:**
- Location: `data.platformInfo.platformUserHandle`
- This should be used as the player identifier in Discord messages

### 2. Percentile Formatting

Each stat includes a `percentile` field that should be formatted as:
- Format: `"Top X%"` where X is `(100 - percentile)`
- Example: If `percentile = 99.0`, display as `"Top 1%"`
- Example: If `percentile = 95.5`, display as `"Top 4.5%"` or `"Top 5%"` (decide on rounding)

### 3. Discord Webhook Integration

**Message Format:**
- Post individual messages for each player OR a single message with all players (to be determined)
- Include player display name prominently
- Format stats in an easy-to-read structure (embed or plain text)
- Show both the stat value and percentile ranking

**Suggested Discord Embed Structure:**
```json
{
  "embeds": [{
    "title": "Player Name - BF6 Stats",
    "color": 3447003,
    "fields": [
      {
        "name": "Matches Won",
        "value": "123 (Top 5%)",
        "inline": true
      },
      {
        "name": "Matches Lost",
        "value": "45 (Top 10%)",
        "inline": true
      },
      // ... additional fields
    ],
    "timestamp": "2025-11-06T00:00:00.000Z"
  }]
}
```

### 4. Configuration Management

**Environment Variables:**
- `DISCORD_WEBHOOK_URL` - Discord webhook URL (required)
- `TRACKER_API_KEY` - Tracker.gg API key if authentication is required (optional)
- `PLAYER_PROFILES` - Comma-separated list of player IDs OR read from a file

**Configuration File (Alternative):**
- Consider using a `config.json` or `players.txt` file for the list of player profiles
- Format: One player ID per line or JSON array

### 5. Player Profile List

**Input Methods:**
1. **Environment Variable**: `PLAYER_PROFILES=3018523426,1234567890,9876543210`
2. **Config File**: `players.txt` with one profile ID per line
3. **Command Line Argument**: `--players 3018523426 1234567890`

**Processing:**
- Iterate through all provided player profiles
- Handle each profile sequentially
- Continue processing remaining profiles if one fails

## Technical Specifications

### Dependencies

- `httpx` or `requests` - HTTP client for API calls
- `python-dotenv` - Environment variable management
- Standard library: `os`, `json`, `sys`

### Error Handling

**API Errors:**
- Handle HTTP errors (404, 429, 500, etc.)
- Log failed profile fetches but continue processing
- Implement rate limiting if necessary (respect API limits)

**Discord Webhook Errors:**
- Retry logic for failed webhook posts (max 3 retries)
- Log Discord API errors
- Handle rate limiting (Discord allows 30 requests per minute per webhook)

**Missing Data:**
- Handle cases where stats might be missing or null
- Display "N/A" for unavailable stats
- Validate that the overview segment exists before processing

### Rate Limiting

- Add configurable delay between API requests (default: 1 second)
- Respect Tracker.gg API rate limits
- Respect Discord webhook rate limits (30/min)

### Logging

- Log each player profile being processed
- Log API response status codes
- Log successful webhook posts
- Log errors with context (player ID, error type, message)

## Data Flow

1. Load configuration (webhook URL, player IDs)
2. For each player ID:
   a. Fetch player data from Tracker.gg API
   b. Parse JSON response
   c. Extract player display name
   d. Find overview segment
   e. Extract required stats with percentiles
   f. Format Discord message/embed
   g. POST to Discord webhook
   h. Log result
3. Complete with summary (X of Y players processed successfully)

## Implementation Phases

### Phase 1: Core Functionality
- Implement API fetching for single player
- Parse and extract required stats
- Basic Discord webhook posting
- Environment variable configuration

### Phase 2: Multi-Player Support
- Iterate through multiple profiles
- Error handling and logging
- Rate limiting

### Phase 3: Polish
- Formatted Discord embeds
- Retry logic
- Configuration file support
- Command-line interface

## Success Criteria

- Successfully fetch stats for all provided player profiles
- Post formatted messages to Discord webhook without errors
- Handle API failures gracefully without stopping execution
- Display percentiles in user-friendly format
- Complete execution with summary log

## Future Enhancements

- Schedule periodic updates (e.g., daily stats posting)
- Compare stats between runs (show improvements)
- Support multiple games beyond BF6
- Interactive Discord bot instead of webhook
- Database storage of historical stats
