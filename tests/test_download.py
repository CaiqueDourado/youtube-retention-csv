import csv

from googleapiclient.errors import HttpError

from youtube_retention_csv import download, duration_seconds, retention_curve


class Call:
    def __init__(self, payload):
        self.payload = payload

    def execute(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


class FakeYouTube:
    """channels/playlistItems/videos with the chained-call shape of the real client."""

    def __init__(self, videos):
        self._videos = videos

    def channels(self):
        return self

    def playlistItems(self):
        return self

    def videos(self):
        return self

    def list(self, **kw):
        if "mine" in kw:
            return Call({"items": [{
                "snippet": {"title": "Canal de teste"},
                "contentDetails": {"relatedPlaylists": {"uploads": "UU123"}},
            }]})
        if "playlistId" in kw:
            return Call({"items": [
                {"contentDetails": {"videoId": v["id"]}} for v in self._videos]})
        wanted = set(kw["id"].split(","))
        return Call({"items": [v for v in self._videos if v["id"] in wanted]})


class FakeAnalytics:
    def __init__(self, curves, quota_after=None):
        self.curves = curves
        self.quota_after = quota_after
        self.calls = 0
        self._video = None

    def reports(self):
        return self

    def query(self, **kw):
        self.calls += 1
        if self.quota_after is not None and self.calls > self.quota_after:
            resp = type("R", (), {"status": 403, "reason": "Forbidden"})()
            return Call(HttpError(resp, b'{"error": {"errors": [{"reason": "quotaExceeded"}]}}'))
        self._video = kw["filters"].split("==")[1]
        rows = self.curves.get(self._video, [])
        return Call({
            "columnHeaders": [{"name": "elapsedVideoTimeRatio"},
                              {"name": "audienceWatchRatio"},
                              {"name": "relativeRetentionPerformance"}],
            "rows": rows,
        })


def video(vid, views, duration="PT4M0S"):
    return {"id": vid,
            "snippet": {"title": "Cover " + vid, "publishedAt": "2026-01-01T00:00:00Z"},
            "contentDetails": {"duration": duration},
            "statistics": {"viewCount": str(views)}}


VIDEOS = [video("aaa", 5000), video("bbb", 300), video("ccc", 50)]
CURVES = {"aaa": [[0.01, 0.95, 0.6], [0.5, 0.4, 0.45], [1.0, 0.1, 0.3]],
          "bbb": [[0.01, 0.9, None], [1.0, 0.2, None]]}


def run(tmp_path, analytics, min_views=200):
    return download(min_views=min_views, out_dir=tmp_path,
                    youtube=FakeYouTube(VIDEOS), analytics=analytics,
                    log=lambda *a: None, sleep=lambda s: None)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_duration_seconds():
    assert duration_seconds("PT4M13S") == 253
    assert duration_seconds("PT1H2M3S") == 3723
    assert duration_seconds("PT45S") == 45
    assert duration_seconds("") == 0


def test_download_writes_both_csvs_most_viewed_first(tmp_path):
    summary = run(tmp_path, FakeAnalytics(CURVES))
    assert summary == {"channel_videos": 3, "target_videos": 2, "downloaded": 2,
                       "already_present": 0, "quota_stopped": False}
    videos = read_csv(tmp_path / "videos.csv")
    assert [v["video_id"] for v in videos] == ["aaa", "bbb", "ccc"]
    rows = read_csv(tmp_path / "retention.csv")
    assert len(rows) == 5  # ccc is below min_views, never queried
    first = rows[0]
    assert first["video_id"] == "aaa" and first["approx_second"] == "2.4"
    assert first["watch_ratio"] == "0.95" and first["relative_retention"] == "0.6"


def test_resume_skips_videos_already_in_the_csv(tmp_path):
    run(tmp_path, FakeAnalytics(CURVES))
    analytics = FakeAnalytics(CURVES)
    summary = run(tmp_path, analytics)
    assert summary["downloaded"] == 0 and summary["already_present"] == 2
    assert analytics.calls == 0
    assert len(read_csv(tmp_path / "retention.csv")) == 5


def test_quota_stop_keeps_what_was_downloaded(tmp_path):
    summary = run(tmp_path, FakeAnalytics(CURVES, quota_after=1))
    assert summary["quota_stopped"] and summary["downloaded"] == 1
    assert {r["video_id"] for r in read_csv(tmp_path / "retention.csv")} == {"aaa"}
    # Next day: the same folder resumes with only the missing video.
    summary = run(tmp_path, FakeAnalytics(CURVES))
    assert summary["downloaded"] == 1 and summary["already_present"] == 1


def test_retention_curve_parses_columns_by_name():
    points = retention_curve(FakeAnalytics(CURVES), "bbb")
    assert points == [(0.01, 0.9, None), (1.0, 0.2, None)]


def test_duplicate_ids_and_min_duration(tmp_path):
    videos = [video("aaa", 5000), video("aaa", 5000),
              video("short", 9000, duration="PT30S")]
    summary = download(min_views=200, min_duration=60, out_dir=tmp_path,
                       youtube=FakeYouTube(videos),
                       analytics=FakeAnalytics(CURVES),
                       log=lambda *a: None, sleep=lambda s: None)
    rows = read_csv(tmp_path / "videos.csv")
    assert [r["video_id"] for r in rows].count("aaa") == 1
    assert summary["downloaded"] == 1  # the Short is skipped by duration
