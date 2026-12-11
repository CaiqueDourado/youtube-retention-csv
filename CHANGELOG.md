# Changelog

## [0.1.0] - 2026-12-11

### Added
- `download()`: lists every upload on the authorized channel, most viewed first, and fetches each video's audience retention curve from the YouTube Analytics API (`audienceWatchRatio` and `relativeRetentionPerformance` by `elapsedVideoTimeRatio`).
- Output as CSV, no database: `videos.csv` (one video per row) and `retention.csv` (one curve point per row, with the approximate second).
- Resume across the daily Analytics quota: videos already in `retention.csv` are skipped, and a quota stop keeps everything downloaded so far.
- `--min-views` cutoff (default 200), because low-audience curves are mostly noise.
- OAuth with the channel owner's account, read-only scopes; the token is saved next to `client_secrets.json`.
- CLI: `youtube-retention-csv [--min-views N] [--out-dir DIR]`.
- Example: `examples/top_moments.py` prints the moments each video held or lost the most audience, with timestamp links.
