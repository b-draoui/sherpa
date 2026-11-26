from __future__ import annotations

from dataclasses import dataclass

import requests

HTB_API = "https://labs.hackthebox.com/api/v4"
_UA = "Mozilla/5.0 (compatible; sherpa/0.1)"


class PlatformError(Exception):
    pass


@dataclass
class Machine:
    name: str
    ip: str


def _parse_active(payload: dict) -> Machine:
    info = payload.get("info")
    if not info:
        raise PlatformError(
            "No active HackTheBox machine. Spawn one on the site first, then "
            "retry."
        )
    ip = info.get("ip")
    name = info.get("name", "htb-machine")
    if not ip:
        raise PlatformError(
            f"HTB reports machine '{name}' but no IP yet — it may still be "
            f"starting. Wait a moment and retry."
        )
    return Machine(name=name, ip=ip)


def htb_active_machine(token: str, base_url: str = HTB_API, timeout: int = 20) -> Machine:
    if not token:
        raise PlatformError(
            "No HackTheBox token. Create an App Token in your HTB profile and set "
            "HTB_TOKEN in your environment or .env."
        )
    url = f"{base_url.rstrip('/')}/machine/active"
    headers = {"Authorization": f"Bearer {token}", "User-Agent": _UA,
               "Accept": "application/json"}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        raise PlatformError(f"Could not reach HackTheBox: {exc}") from exc
    if resp.status_code == 401:
        raise PlatformError("HackTheBox rejected the token (401). Check HTB_TOKEN.")
    if resp.status_code >= 400:
        raise PlatformError(f"HackTheBox API error {resp.status_code}: {resp.text[:200]}")
    try:
        payload = resp.json()
    except ValueError as exc:
        raise PlatformError("HackTheBox returned a non-JSON response.") from exc
    return _parse_active(payload)


def load_tasks(path: str) -> str:
    from pathlib import Path
    p = Path(path).expanduser()
    if not p.is_file():
        raise PlatformError(f"Tasks file not found: {p}")
    return p.read_text(encoding="utf-8", errors="replace").strip()
