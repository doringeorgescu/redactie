import os

os.environ.setdefault("GEMINI_MODEL", "gemini-3.1-flash-lite")

from redactie.agents.reporter.agent import read_rss  # noqa: E402


def test_read_rss_rejects_local_files():
    assert read_rss("file:///etc/hosts", 3)["status"] == "error"
