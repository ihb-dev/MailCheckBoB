"""Process-wide DNS resolution cache.

Every IMAP/POP3 connection calls ``socket.getaddrinfo()`` again for the same
host.  With hundreds of worker threads that means hundreds of identical OS
resolver round-trips per second.  This module installs a caching wrapper
around ``socket.getaddrinfo`` so each host is resolved once per TTL.

Positive results are cached for 5 minutes, failures for 30 seconds (so a
temporarily unreachable host is retried quickly).  IP literals and
``host=None`` calls bypass the cache entirely.
"""

from __future__ import annotations

import ipaddress
import socket
import threading
import time

POSITIVE_TTL = 300.0     # seconds
NEGATIVE_TTL = 30.0
MAX_ENTRIES = 20_000

_orig_getaddrinfo = socket.getaddrinfo
_cache: dict[tuple, tuple[float, object]] = {}
_lock = threading.Lock()
_installed = False


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _cached_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    # Only cache ordinary hostnames.
    if not isinstance(host, str) or _is_ip_literal(host):
        return _orig_getaddrinfo(host, port, family, type, proto, flags)

    key = (host, port, family, type, proto, flags)
    now = time.monotonic()
    with _lock:
        entry = _cache.get(key)
        if entry is not None and entry[0] > now:
            result = entry[1]
            if isinstance(result, BaseException):
                raise result
            return list(result)

    try:
        result = _orig_getaddrinfo(host, port, family, type, proto, flags)
    except OSError as exc:
        with _lock:
            _cache[key] = (now + NEGATIVE_TTL, exc)
        raise

    with _lock:
        if len(_cache) >= MAX_ENTRIES:            # simple bound against growth
            expired = [k for k, (exp, _) in _cache.items() if exp <= now]
            for k in expired:
                del _cache[k]
            while len(_cache) >= MAX_ENTRIES:     # still full → drop oldest
                _cache.pop(next(iter(_cache)), None)
        _cache[key] = (now + POSITIVE_TTL, tuple(result))
    return list(result)


def install() -> None:
    """Idempotently install the caching resolver."""
    global _installed
    if _installed:
        return
    socket.getaddrinfo = _cached_getaddrinfo
    _installed = True


def uninstall() -> None:
    """Restore the original resolver (mainly for tests)."""
    global _installed
    if _installed:
        socket.getaddrinfo = _orig_getaddrinfo
        _installed = False


def clear() -> None:
    with _lock:
        _cache.clear()


def stats() -> dict:
    with _lock:
        return {"entries": len(_cache), "installed": _installed}
