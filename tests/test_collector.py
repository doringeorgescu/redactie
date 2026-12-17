from datetime import datetime, timezone
from pathlib import Path

from redactie import collector

FEED = (Path(__file__).parent / "fixtures" / "feed.xml").read_bytes()
NOW = datetime(2026, 12, 16, 21, 0, tzinfo=timezone.utc)


def test_parse_feed_normalizes_and_filters():
    [article] = collector.parse_feed(FEED, now=NOW)
    assert article["url"] == "https://exemplu.ro/a?id=7"
    assert article["title"] == "Primul & cel mai nou"
    assert article["summary"] == "Un rezumat"
    assert article["published_at"] == datetime(2026, 12, 16, 20, 0, tzinfo=timezone.utc)
    assert article["image_url"] == "https://img.exemplu.ro/a.jpg?w=800&h=600"


def test_future_dates_are_clamped():
    early = datetime(2026, 12, 16, 19, 0, tzinfo=timezone.utc)
    assert collector.parse_feed(FEED, now=early)[0]["published_at"] == early
