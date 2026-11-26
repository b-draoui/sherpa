from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass


class ScopeError(Exception):
    pass


@dataclass
class ScopeResult:
    target: str
    host: str
    ip: str
    is_private: bool
    allowed: bool
    reason: str


def _normalise(target: str) -> str:
    host = target.strip()
    if "://" in host:
        host = host.split("://", 1)[1]
    host = host.split("/", 1)[0]
    host = host.rsplit("@", 1)[-1]
    if host.startswith("[") and "]" in host:
        host = host[1 : host.index("]")]
    elif host.count(":") == 1:
        host = host.split(":", 1)[0]
    return host


def _resolve(host: str) -> str:
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    try:
        return socket.gethostbyname(host)
    except socket.gaierror as exc:
        raise ScopeError(f"Could not resolve '{host}': {exc}") from exc


def check_target(target: str, allow: list[str], allow_public: bool) -> ScopeResult:
    host = _normalise(target)
    ip = _resolve(host)
    addr = ipaddress.ip_address(ip)
    is_private = addr.is_private or addr.is_loopback

    networks = []
    for cidr in allow:
        try:
            networks.append(ipaddress.ip_network(cidr, strict=False))
        except ValueError as exc:
            raise ScopeError(f"Invalid CIDR in scope.allow: '{cidr}' ({exc})") from exc

    in_allowlist = any(addr in net for net in networks)

    if in_allowlist:
        return ScopeResult(target, host, ip, is_private, True,
                           f"{ip} is inside your allowed lab ranges.")
    if is_private:
        return ScopeResult(target, host, ip, is_private, False,
                           f"{ip} is private but not in scope.allow. Add its "
                           f"range to sherpa.yaml if this is really your lab.")
    if allow_public:
        return ScopeResult(target, host, ip, is_private, True,
                           f"{ip} is public and scope.allow_public is on. "
                           f"Make sure you are authorised to test it.")
    return ScopeResult(target, host, ip, is_private, False,
                       f"{ip} is a public address. Sherpa only touches lab "
                       f"ranges. If you own this host, set scope.allow_public.")
