from __future__ import annotations

import html
import re
import urllib.parse
from dataclasses import dataclass

import requests

from .knowledge import redact

_UA = "Mozilla/5.0 (compatible; sherpa/0.1)"
_DDG = "https://html.duckduckgo.com/html/"
_RESULT = re.compile(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"', re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"[ \t]+")
_BLANKS = re.compile(r"\n\s*\n\s*\n+")


class WriteupError(Exception):
    pass


@dataclass
class Writeup:
    text: str
    source: str


def _real_url(href: str) -> str:
    if href.startswith("//"):
        href = "https:" + href
    parsed = urllib.parse.urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        qs = urllib.parse.parse_qs(parsed.query)
        if "uddg" in qs:
            return qs["uddg"][0]
    return href


def search_writeups(query: str, limit: int = 6, timeout: int = 20) -> list[str]:
    try:
        resp = requests.post(_DDG, data={"q": query}, headers={"User-Agent": _UA},
                             timeout=timeout)
    except requests.RequestException as exc:
        raise WriteupError(f"Search failed: {exc}") from exc
    if resp.status_code >= 400:
        raise WriteupError(f"Search returned HTTP {resp.status_code}.")
    urls, seen = [], set()
    for href in _RESULT.findall(resp.text):
        url = _real_url(html.unescape(href))
        if url not in seen and url.startswith("http"):
            seen.add(url)
            urls.append(url)
        if len(urls) >= limit:
            break
    return urls


def html_to_text(page: str) -> str:
    page = re.sub(r"(?is)<(script|style|nav|footer|header)[^>]*>.*?</\1>", " ", page)
    page = re.sub(r"(?i)<br\s*/?>", "\n", page)
    page = re.sub(r"(?i)</(p|div|li|h[1-6]|tr)>", "\n", page)
    text = html.unescape(_TAG.sub("", page))
    text = _WS.sub(" ", text)
    return _BLANKS.sub("\n\n", text).strip()


def fetch_writeup(url: str, timeout: int = 20) -> str:
    try:
        resp = requests.get(url, headers={"User-Agent": _UA}, timeout=timeout)
    except requests.RequestException as exc:
        raise WriteupError(f"Could not fetch {url}: {exc}") from exc
    if resp.status_code >= 400:
        raise WriteupError(f"{url} returned HTTP {resp.status_code}.")
    return html_to_text(resp.text)


def _match_score(text: str, services: list[str]) -> int:
    low = text.lower()
    return sum(1 for s in services if s and s.lower() in low)


def auto_writeup(
    name: str,
    services: list[str] | None = None,
    *,
    platform: str = "",
    max_candidates: int = 4,
    min_chars: int = 600,
) -> Writeup | None:
    services = services or []
    terms = f"{name} {platform} writeup walkthrough".strip()
    urls = search_writeups(terms)

    best: Writeup | None = None
    best_score = -1
    for url in urls[:max_candidates]:
        try:
            text = fetch_writeup(url)
        except WriteupError:
            continue
        if len(text) < min_chars:
            continue
        score = _match_score(text, services)
        if score > best_score:
            best, best_score = Writeup(text=redact(text), source=url), score
        if score >= 2:
            break
    return best
