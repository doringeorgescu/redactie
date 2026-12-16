"""Cereri HTTP politicoase: User-Agent identificabil, timeout, limită de mărime."""

import urllib.request

USER_AGENT = "Redactia/0.1 (proiect personal, necomercial)"
MAX_BYTES = 8_000_000


def fetch(url: str, timeout: int = 20) -> bytes:
    if not url.startswith(("http://", "https://")):
        raise ValueError("Doar adrese http/https.")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(MAX_BYTES)
