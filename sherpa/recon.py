from __future__ import annotations

import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field

import requests
import urllib3

from .scope import ScopeResult

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


@dataclass
class Service:
    port: int
    protocol: str
    name: str = ""
    product: str = ""
    version: str = ""

    def describe(self) -> str:
        bits = [f"{self.port}/{self.protocol}", self.name]
        if self.product:
            bits.append(self.product)
        if self.version:
            bits.append(self.version)
        return " ".join(b for b in bits if b)


@dataclass
class ReconResult:
    target: str
    ip: str
    services: list[Service] = field(default_factory=list)
    http_notes: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "target": self.target,
            "ip": self.ip,
            "services": [asdict(s) for s in self.services],
            "http_notes": self.http_notes,
            "errors": self.errors,
        }

    def as_prompt_text(self) -> str:
        lines = [f"Target: {self.target} ({self.ip})", "Open services:"]
        if self.services:
            lines += [f"  - {s.describe()}" for s in self.services]
        else:
            lines.append("  (none found or scan unavailable)")
        if self.http_notes:
            lines.append("HTTP fingerprint:")
            lines += [f"  - {n}" for n in self.http_notes]
        if self.errors:
            lines.append("Recon notes:")
            lines += [f"  - {e}" for e in self.errors]
        return "\n".join(lines)


def run_recon(scope: ScopeResult, *, fast: bool = False) -> ReconResult:
    result = ReconResult(target=scope.host, ip=scope.ip)
    if shutil.which("nmap"):
        _nmap(scope.ip, result, fast=fast)
    else:
        result.errors.append(
            "nmap not found on PATH — install it for service detection. "
            "Falling back to an HTTP probe only."
        )
    _http_fingerprint(scope.ip, result)
    return result


def _nmap(ip: str, result: ReconResult, *, fast: bool) -> None:
    args = ["nmap", "-sV", "-oX", "-", "-T4"]
    args += ["--top-ports", "1000"] if fast else ["-p-"]
    args.append(ip)
    try:
        proc = subprocess.run(
            args, capture_output=True, text=True, timeout=900, check=False
        )
    except subprocess.TimeoutExpired:
        result.errors.append("nmap timed out (900s). Try --fast for a quicker sweep.")
        return
    except OSError as exc:
        result.errors.append(f"Could not run nmap: {exc}")
        return
    if proc.returncode != 0 and not proc.stdout:
        result.errors.append(f"nmap failed: {proc.stderr.strip()[:200]}")
        return
    _parse_nmap_xml(proc.stdout, result)


def _parse_nmap_xml(xml_text: str, result: ReconResult) -> None:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        result.errors.append(f"Could not parse nmap output: {exc}")
        return
    for host in root.findall("host"):
        for port in host.findall("./ports/port"):
            state = port.find("state")
            if state is None or state.get("state") != "open":
                continue
            svc = port.find("service")
            result.services.append(
                Service(
                    port=int(port.get("portid", "0")),
                    protocol=port.get("protocol", "tcp"),
                    name=(svc.get("name", "") if svc is not None else ""),
                    product=(svc.get("product", "") if svc is not None else ""),
                    version=(svc.get("version", "") if svc is not None else ""),
                )
            )
    result.services.sort(key=lambda s: s.port)


def _http_fingerprint(ip: str, result: ReconResult) -> None:
    web_ports = [s.port for s in result.services if s.name.startswith("http")]
    if not web_ports:
        web_ports = [80]
    for port in web_ports:
        scheme = "https" if port in (443, 8443) else "http"
        url = f"{scheme}://{ip}:{port}/"
        try:
            resp = requests.get(url, timeout=10, verify=False, allow_redirects=True)
        except requests.RequestException:
            continue
        server = resp.headers.get("Server", "unknown server")
        note = f"{url} -> HTTP {resp.status_code}, {server}"
        title = _html_title(resp.text)
        if title:
            note += f', title "{title}"'
        result.http_notes.append(note)


def _html_title(html: str) -> str:
    lower = html.lower()
    start = lower.find("<title>")
    if start == -1:
        return ""
    end = lower.find("</title>", start)
    if end == -1:
        return ""
    return html[start + 7 : end].strip()[:120]
