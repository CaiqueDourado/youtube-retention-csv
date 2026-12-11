"""Print the moments each video held or lost the most audience.

    python examples/top_moments.py [folder-with-the-csvs]

For every video in retention.csv, finds the stretch where the audience
grew or held best (people rewinding or staying) and the stretch where it
fell fastest, and prints both as timestamp links. What was on screen at
that second is the part worth studying.
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
titles = {}
with open(folder / "videos.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        titles[row["video_id"]] = row["title"]

curves = defaultdict(list)
with open(folder / "retention.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["watch_ratio"]:
            curves[row["video_id"]].append(
                (float(row["approx_second"]), float(row["watch_ratio"])))

for video_id, points in curves.items():
    points.sort()
    # Change over a window of 5 points, to smooth single-point noise.
    deltas = [(points[i + 5][1] - points[i][1], points[i][0])
              for i in range(len(points) - 5)]
    if not deltas:
        continue
    best = max(deltas)
    worst = min(deltas)
    print(titles.get(video_id, video_id))
    for label, (delta, second) in (("held/grew", best), ("fell     ", worst)):
        print("  %s %+.1f%% from %5.1fs  https://youtu.be/%s?t=%d"
              % (label, delta * 100, second, video_id, second))
