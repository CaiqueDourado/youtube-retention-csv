"""youtube-retention-csv: the retention curve of every video on your channel, as CSV."""

from .core import (
    MissingCredential,
    NoChannel,
    already_downloaded,
    authorize,
    download,
    duration_seconds,
    list_videos,
    retention_curve,
)

__version__ = "0.1.0"
__all__ = ["download", "authorize", "list_videos", "retention_curve",
           "already_downloaded", "duration_seconds",
           "MissingCredential", "NoChannel", "__version__"]
