"""Download logic: list the channel's videos, fetch each retention curve, append to CSV."""

import csv
import os
import re
import time
from datetime import date
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = [
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/youtube.readonly",
]

VIDEO_FIELDS = ["video_id", "title", "published_at", "duration_sec", "views", "url"]
RETENTION_FIELDS = ["video_id", "video_fraction", "approx_second",
                    "watch_ratio", "relative_retention"]


class MissingCredential(RuntimeError):
    """client_secrets.json not found where the script expected it."""


class NoChannel(RuntimeError):
    """The authorized account has no YouTube channel."""


def authorize(folder="."):
    """OAuth with the channel owner's account. First run opens the browser.

    Reads client_secrets.json from `folder` and saves the token next to it,
    so later runs do not ask again.
    """
    folder = Path(folder)
    secret_file = folder / "client_secrets.json"
    token_file = folder / "token.json"
    creds = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not secret_file.exists():
            raise MissingCredential(
                "client_secrets.json not found in %s. Download the OAuth client "
                "JSON (Desktop type) from the Google Cloud Console and save it "
                "with that name there." % folder
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), SCOPES)
        creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json(), encoding="utf-8")
    return creds


def duration_seconds(iso):
    """ISO 8601 duration from the Data API (PT4M13S) to seconds."""
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def list_videos(youtube, log=print):
    """Every upload on the authorized channel, most viewed first."""
    channel = youtube.channels().list(part="contentDetails,snippet", mine=True).execute()
    items = channel.get("items", [])
    if not items:
        raise NoChannel("No channel found on this account. Did you authorize the right one?")
    uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    log("Channel: " + items[0]["snippet"]["title"])

    ids = []
    page = None
    while True:
        resp = youtube.playlistItems().list(
            part="contentDetails", playlistId=uploads, maxResults=50, pageToken=page
        ).execute()
        ids += [i["contentDetails"]["videoId"] for i in resp.get("items", [])]
        page = resp.get("nextPageToken")
        if not page:
            break
    ids = list(dict.fromkeys(ids))  # pages can overlap; one row per video

    videos = []
    for i in range(0, len(ids), 50):
        resp = youtube.videos().list(
            part="snippet,contentDetails,statistics", id=",".join(ids[i:i + 50])
        ).execute()
        for v in resp.get("items", []):
            videos.append({
                "video_id": v["id"],
                "title": v["snippet"]["title"],
                "published_at": v["snippet"]["publishedAt"][:10],
                "duration_sec": duration_seconds(v["contentDetails"]["duration"]),
                "views": int(v["statistics"].get("viewCount", 0)),
                "url": "https://www.youtube.com/watch?v=" + v["id"],
            })
    videos = list({v["video_id"]: v for v in videos}.values())
    videos.sort(key=lambda v: v["views"], reverse=True)
    return videos


def retention_curve(analytics, video_id, today=None):
    """One video's curve: (video_fraction, watch_ratio, relative_retention) points."""
    resp = analytics.reports().query(
        ids="channel==MINE",
        startDate="2010-01-01",
        endDate=(today or date.today()).isoformat(),
        metrics="audienceWatchRatio,relativeRetentionPerformance",
        dimensions="elapsedVideoTimeRatio",
        filters="video==" + video_id,
    ).execute()
    columns = [c["name"] for c in resp.get("columnHeaders", [])]
    points = []
    for row in resp.get("rows", []):
        data = dict(zip(columns, row))
        points.append((
            float(data.get("elapsedVideoTimeRatio", 0)),
            data.get("audienceWatchRatio"),
            data.get("relativeRetentionPerformance"),
        ))
    return points


def already_downloaded(retention_file):
    """Video ids already present in retention.csv (the resume memory)."""
    done = set()
    if os.path.exists(retention_file):
        with open(retention_file, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                done.add(row["video_id"])
    return done


def is_quota_error(error):
    return error.resp.status == 403 and b"quota" in error.content.lower()


def download(min_views=200, min_duration=0, out_dir=".", youtube=None, analytics=None,
             log=print, sleep=time.sleep):
    """Write videos.csv and append every missing curve to retention.csv.

    Returns a summary dict: videos on the channel, videos at or above
    min_views, curves downloaded now, curves already present, and whether
    the daily Analytics quota stopped the run (resume tomorrow).
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if youtube is None or analytics is None:
        creds = authorize(out_dir)
        youtube = youtube or build("youtube", "v3", credentials=creds)
        analytics = analytics or build("youtubeAnalytics", "v2", credentials=creds)

    videos = list_videos(youtube, log=log)
    log("%d videos on the channel." % len(videos))

    videos_file = out_dir / "videos.csv"
    with open(videos_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=VIDEO_FIELDS)
        writer.writeheader()
        writer.writerows(videos)
    log("videos.csv written.")

    retention_file = out_dir / "retention.csv"
    target = [v for v in videos if v["views"] >= min_views
              and v["duration_sec"] > min_duration]
    done = already_downloaded(retention_file)
    pending = [v for v in target if v["video_id"] not in done]
    already = len(done & {v["video_id"] for v in target})
    log("%d videos with %d+ views; %d already in the CSV; %d to download now."
        % (len(target), min_views, already, len(pending)))

    summary = {"channel_videos": len(videos), "target_videos": len(target),
               "downloaded": 0, "already_present": already, "quota_stopped": False}
    is_new = not retention_file.exists()
    with open(retention_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(RETENTION_FIELDS)
        for n, v in enumerate(pending, 1):
            try:
                points = retention_curve(analytics, v["video_id"])
            except HttpError as e:
                if is_quota_error(e):
                    log("Daily Analytics API quota reached. "
                        "Run again tomorrow and it resumes from here.")
                    summary["quota_stopped"] = True
                    return summary
                log("[%d/%d] ERROR %s: %s" % (n, len(pending), v["title"][:60], e))
                continue
            for fraction, watch_ratio, relative in points:
                writer.writerow([v["video_id"], fraction,
                                 round(fraction * v["duration_sec"], 1),
                                 watch_ratio, relative])
            f.flush()
            summary["downloaded"] += 1
            log("[%d/%d] %7d views  %s" % (n, len(pending), v["views"], v["title"][:70]))
            sleep(0.2)
    return summary
