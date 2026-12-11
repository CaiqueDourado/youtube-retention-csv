"""Command line: youtube-retention-csv [--min-views N] [--out-dir DIR]"""

import argparse
import sys

from . import __version__
from .core import MissingCredential, NoChannel, download


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="youtube-retention-csv",
        description="Download the audience retention curve of every video on "
                    "your YouTube channel into CSV.")
    parser.add_argument("--min-views", type=int, default=200,
                        help="only download videos with at least N views (default 200)")
    parser.add_argument("--min-duration", type=int, default=0,
                        help="only download videos longer than N seconds "
                             "(default 0; use 60 to skip Shorts)")
    parser.add_argument("--out-dir", default=".",
                        help="folder for client_secrets.json, token.json and the CSVs "
                             "(default: current folder)")
    parser.add_argument("--version", action="version",
                        version="youtube-retention-csv " + __version__)
    args = parser.parse_args(argv)
    try:
        summary = download(min_views=args.min_views,
                           min_duration=args.min_duration, out_dir=args.out_dir)
    except (MissingCredential, NoChannel) as e:
        print(e, file=sys.stderr)
        return 1
    if not summary["quota_stopped"]:
        print("Done. videos.csv and retention.csv are ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
