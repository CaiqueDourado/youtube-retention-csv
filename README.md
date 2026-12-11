# youtube-retention-csv

[![tests](https://github.com/CaiqueDourado/youtube-retention-csv/actions/workflows/tests.yml/badge.svg)](https://github.com/CaiqueDourado/youtube-retention-csv/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

[Leia em português](README.pt-BR.md)

![youtube-retention-csv](docs/img/cover.png)

Downloads the audience retention curve of every video on your own YouTube channel, through the official Analytics API, and **saves it as CSV**:

1. lists every upload on the channel, most viewed first;
2. fetches each video's retention curve (`audienceWatchRatio` and `relativeRetentionPerformance` by `elapsedVideoTimeRatio`);
3. writes `videos.csv` (one video per row) and `retention.csv` (one curve point per row, with the approximate second);
4. resumes across the daily API quota, without downloading the same curve twice.

```bash
youtube-retention-csv                  # videos with 200+ views, into the current folder
youtube-retention-csv --min-views 100  # lower the cutoff
youtube-retention-csv --out-dir data/  # credential, token and CSVs in data/
```

## Where it comes from

I record bass covers. Years of them. I wanted to know which bass lines held people and which ones made them leave, second by second, across the whole channel at once.

Retention is not public data. YouTube Studio shows the curve one video at a time, and exporting a channel's worth of curves by hand is not a plan. The Analytics API returns the same curve for every video, but only to the channel owner, with OAuth.

This channel has nothing to do with my product review site, so I did not want a pipeline or a database. I wanted a file I could hand to whoever is analyzing, including future me. That is the whole design: a script, two CSVs, analysis wherever.

![What one curve looks like](docs/img/curve.png)

Lessons that are now code:

- **The quota shapes the order.** The Analytics API allows 200 queries a day by default, and each video costs one. So the download goes most viewed first, skips what is already in the CSV, and stops cleanly when the quota ends. Tomorrow it continues where it stopped.
- **The curve is a fraction, not seconds.** About 100 points per video, from 0.01 to 1.00 of the duration. On a 4-minute video each point covers roughly 2.4 seconds. The CSV carries the approximate second next to the fraction, so analysis does not redo that math.
- **Small videos have noisy curves, and no relative retention.** `relativeRetentionPerformance` comes back empty below some audience size, and a curve built from 40 views is mostly two people rewinding. The default cutoff is 200 views for that reason.
- **Brand Accounts need the right pick.** If the channel is a Brand Account, the authorization screen asks which channel. Picking the personal one downloads an empty channel, politely.

## How it works

```mermaid
flowchart TD
  A["youtube-retention-csv"] --> B{"client_secrets.json<br/>present?"}
  B -- no --> E1["error: where to get the credential"]
  B -- yes --> C["authorize (browser, first run only)<br/>read-only scopes, token.json saved"]
  C --> D["list every upload<br/>most viewed first"]
  D --> V["write videos.csv"]
  V --> F{"views >= min_views<br/>and duration > 0?"}
  F -- no --> S1["skip: noisy curve"]
  F -- yes --> G{"already in<br/>retention.csv?"}
  G -- yes --> S2["skip: resume"]
  G -- no --> Q["one Analytics query<br/>the video's curve"]
  Q -- "quota ended" --> S3["stop, keep everything<br/>run again tomorrow"]
  Q -- ok --> W["append ~100 rows<br/>fraction, second, watch ratio"]
  W --> F
```

| File | One row is | Columns |
| --- | --- | --- |
| `videos.csv` | a video | `video_id`, `title`, `published_at`, `duration_sec`, `views`, `url` |
| `retention.csv` | a curve point | `video_id`, `video_fraction`, `approx_second`, `watch_ratio`, `relative_retention` |

**Order.** Most viewed first, always. If the quota cuts the run, the videos that matter are already in.

**Resume.** `retention.csv` is its own memory. A video whose id is already there is never queried again, so re-running is cheap and safe.

**Quota.** 200 Analytics queries a day on the default quota. A channel with more than 200 videos above the cutoff takes two days, and the script says so instead of failing.

## Install

```bash
pip install "youtube-retention-csv @ git+https://github.com/CaiqueDourado/youtube-retention-csv"
```

From a clone of this repository, use a virtual environment so the Google libraries stay inside the project folder:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell
source .venv/bin/activate    # Linux / macOS
pip install -e .
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process RemoteSigned` once in that terminal and activate again. While the environment is active, `(.venv)` shows at the start of the prompt. Next time, just activate and run; no reinstall needed.

## Your credential (one time)

The API only hands retention data to the channel owner, so you need your own Google credential. Five minutes, once:

![Getting your Google credential](docs/img/credential-steps.png)

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a new project, named whatever you like.
2. Under **APIs & Services → Library**, enable two APIs: **YouTube Data API v3** and **YouTube Analytics API**.
3. Under **APIs & Services → OAuth consent screen**, choose **External**, fill in the app name and your email, and add your own email under **Test users**.
4. Under **APIs & Services → Credentials**, click **Create credentials → OAuth client ID**, type **Desktop app**.
5. Download the JSON, rename it to `client_secrets.json`, and put it in the folder you run from (or in `--out-dir`). The file you downloaded should look like [`client_secrets.example.json`](client_secrets.example.json), with your real values in place of the placeholders.

Your `client_secrets.json` and the `token.json` created on first run are private. This repository's `.gitignore` already ignores both, and the generated CSVs.

## Command line

```bash
youtube-retention-csv                              # 200+ views, current folder
youtube-retention-csv --min-views 50               # include smaller videos
youtube-retention-csv --out-dir data/              # credential, token and CSVs in data/
python examples/top_moments.py data/               # held/lost moments, with timestamp links
```

`examples/top_moments.py` reads the two CSVs and prints, per video, the stretch where the audience held or grew the most and the stretch where it fell fastest, each as a `youtu.be/...?t=` link. What was on screen at that second is the part worth studying.

## Scope

This reads your own channel with your own authorization, through the official API, with read-only scopes. It does not scrape Studio, it does not touch other people's channels (the API would refuse), and the data stays in your folder. What you conclude from your curves is your business.

## Limits

- The curve has about 100 points per video. Enough to locate a stretch, not a frame.
- Retention is aggregated over the video's whole life. There is no per-day curve in this report, so a video that changed audience over the years shows the average of all of it.
- Shorts and very short videos have barely useful curves. The view cutoff helps; filtering by duration in your analysis is wise.
- The 200-queries-a-day quota is Google's default. You can request more in the Cloud Console if your channel is big.

## Related

- [scrapladder](https://github.com/CaiqueDourado/scrapladder): the same idea for web pages (HTTP, browser TLS, headless browsers, scraping APIs).
- [transcriptladder](https://github.com/CaiqueDourado/transcriptladder): YouTube transcripts that keep working (captions first, speech recognition last).
- [llm-cost-kit](https://github.com/CaiqueDourado/llm-cost-kit): what each LLM call really cost.
- [pros-e-contras-ptbr](https://github.com/CaiqueDourado/pros-e-contras-ptbr): pros and cons from Portuguese reviews.

## License

[MIT](LICENSE) © Caique Dourado
