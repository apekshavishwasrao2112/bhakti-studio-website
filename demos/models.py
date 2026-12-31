import re
from urllib.parse import parse_qs, urlsplit

from django.core.exceptions import ValidationError
from django.db import models


YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}
YOUTUBE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_youtube_video_id(value):
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or (parts.hostname or "").lower() not in YOUTUBE_HOSTS:
        return None

    hostname = (parts.hostname or "").lower()
    path_segments = [segment for segment in parts.path.split("/") if segment]
    if hostname == "youtu.be":
        video_id = path_segments[0] if path_segments else None
    elif parts.path.rstrip("/") == "/watch":
        video_id = parse_qs(parts.query).get("v", [None])[0]
    elif len(path_segments) >= 2 and path_segments[0] in {"embed", "shorts", "live", "v"}:
        video_id = path_segments[1]
    else:
        video_id = None

    return video_id if video_id and YOUTUBE_ID_PATTERN.fullmatch(video_id) else None


def validate_youtube_url(value):
    if extract_youtube_video_id(value) is None:
        raise ValidationError("Enter a valid YouTube video, short, or embed URL.")


class Demo(models.Model):
    title = models.CharField(max_length=255)
    video_url = models.URLField(max_length=500, validators=[validate_youtube_url])
    language = models.CharField(max_length=20, db_index=True)
    category = models.CharField(max_length=50, default="general", db_index=True)
    is_new = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=["language", "category"])]
        constraints = [models.UniqueConstraint(fields=["video_url", "language", "category"], name="unique_demo_video_category")]

    @property
    def video_id(self):
        return extract_youtube_video_id(self.video_url) or ""

    @property
    def embed_url(self):
        video_id = self.video_id
        return f"https://www.youtube.com/embed/{video_id}" if video_id else ""

    def __str__(self):
        return self.title
