"""Intelligent IMAP/POP3 server detection.

Resolution order for a domain:

1. Exact provider-database / regional-alias lookup   (no network — instant)
2. Module-level result cache                        (no network — instant)
3. MX lookup via the built-in DNS resolver          (no third-party deps;
                                                     ``dnspython`` is used
                                                     automatically when present)
4. MX fingerprint matching against known providers  (Google, Microsoft,
                                                     Yahoo, GMX, Zoho, …)
5. Concurrent port probing of derived candidate hosts (imap./mail./pop. on
                                                     the domain and its MX)

Everything is timeout-bounded and cached (positive and negative), so the
engine never blocks longer than a few seconds on any single domain.
"""

from __future__ import annotations

import logging
import random
import socket
import ssl
import struct
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from core.models import ServerConfig, Protocol
from core.providers import (
    get_servers_for_domain, is_known_domain, has_no_imap,
)

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Known server groups used by MX fingerprints
# ─────────────────────────────────────────────────────────────────────────────

def _i(host: str, port: int = 993, prio: int = 1) -> ServerConfig:
    return ServerConfig(host, port,
                        Protocol.IMAP_SSL if port == 993 else Protocol.IMAP, prio)


def _p(host: str, port: int = 995, prio: int = 2) -> ServerConfig:
    return ServerConfig(host, port,
                        Protocol.POP3_SSL if port == 995 else Protocol.POP3, prio)


_GMAIL    = [_i("imap.gmail.com"), _i("imap.googlemail.com", 993, 2),
             _p("pop.gmail.com", 995, 3)]
_OUTLOOK  = [_i("imap-mail.outlook.com"), _i("outlook.office365.com", 993, 2),
             _p("outlook.office365.com", 995, 3)]
_YAHOO    = [_i("imap.mail.yahoo.com"), _p("pop.mail.yahoo.com", 995, 2)]
_YAHOO_JP = [_p("pop.mail.yahoo.co.jp", 995, 1)]
_AOL      = [_i("imap.aol.com"), _p("pop.aol.com", 995, 2)]
_GMX      = [_i("imap.gmx.net"), _i("imap.gmx.com", 993, 2),
             _p("pop.gmx.net", 995, 3)]
_MAILCOM  = [_i("imap.mail.com"), _i("imap.gmx.net", 993, 2),
             _p("pop.mail.com", 995, 3)]
_ZOHO     = [_i("imap.zoho.com"), _p("pop.zoho.com", 995, 2)]
_ZOHO_EU  = [_i("imap.zoho.eu"), _p("pop.zoho.eu", 995, 2)]
_ZOHO_IN  = [_i("imap.zoho.in"), _p("pop.zoho.in", 995, 2)]
_ZOHO_AU  = [_i("imap.zoho.com.au"), _p("pop.zoho.com.au", 995, 2)]
_YANDEX   = [_i("imap.yandex.com"), _i("imap.yandex.ru", 993, 2),
             _p("pop.yandex.com", 995, 3)]
_MAILRU   = [_i("imap.mail.ru"), _p("pop.mail.ru", 995, 2)]
_QQ       = [_i("imap.qq.com"), _p("pop.qq.com", 995, 2)]
_APPLE    = [_i("imap.mail.me.com")]
_GODADDY  = [_i("imap.secureserver.net"), _p("pop.secureserver.net", 995, 2)]
_PRIVATE  = [_i("mail.privateemail.com"), _p("mail.privateemail.com", 995, 2)]
_FASTMAIL = [_i("imap.fastmail.com"), _i("imap.fastmail.fm", 993, 2)]
_163      = [_i("imap.163.com"), _p("pop.163.com", 995, 2)]
_126      = [_i("imap.126.com"), _p("pop.126.com", 995, 2)]
_YEAH     = [_i("imap.yeah.net"), _p("pop.yeah.net", 995, 2)]
_NAVER    = [_i("imap.naver.com"), _p("pop.naver.com", 995, 2)]
_DAUM     = [_i("imap.daum.net"), _p("pop.daum.net", 995, 2)]
_IONOS    = [_i("imap.ionos.com"), _i("imap.ionos.de", 993, 2),
             _p("pop.ionos.com", 995, 3)]
_FREE     = [_i("imap.free.fr"), _p("pop.free.fr", 995, 2)]
_LAPoste  = [_i("imap.laposte.net"), _p("pop.laposte.net", 995, 2)]
_ORANGE   = [_i("imap.orange.fr"), _p("pop.orange.fr", 995, 2)]
_SFR      = [_i("imap.sfr.fr"), _p("pop.sfr.fr", 995, 2)]
_NO_IMAP: list = []        # definitively no IMAP/POP3 (Proton, Tutanota, …)

# Ordered fingerprint table: (key, servers).  ``None`` servers = provider is
# known to expose no IMAP/POP3 at all → stop detection, do not probe.
_MX_FINGERPRINTS: list[tuple[str, list | None]] = [
    # ── no-IMAP providers ────────────────────────────────────────────────────
    ("protonmail.ch", None), ("proton.me", None), ("protonmail.com", None),
    ("tutanota.com", None), ("tuta.com", None), ("keemail.me", None),
    ("tuta.io", None),
    # ── Google (incl. Google Workspace) ──────────────────────────────────────
    ("google.com", _GMAIL), ("googlemail.com", _GMAIL), ("google", _GMAIL),
    # ── Microsoft 365 / Outlook.com ─────────────────────────────────────────
    ("protection.outlook.com", _OUTLOOK), ("office365.com", _OUTLOOK),
    ("outlook.com", _OUTLOOK), ("microsoft.com", _OUTLOOK),
    ("microsoft", _OUTLOOK),
    # ── Yahoo (+ regional) ───────────────────────────────────────────────────
    ("yahoo.co.jp", _YAHOO_JP), ("yahoo.com", _YAHOO), ("yahoodns.net", _YAHOO),
    ("yahoo", _YAHOO),
    # ── GMX / Mail.com ───────────────────────────────────────────────────────
    ("gmx.net", _GMX), ("gmx.com", _GMX), ("gmx.de", _GMX), ("gmx", _GMX),
    ("mail.com", _MAILCOM),
    # ── Zoho (region-specific) ───────────────────────────────────────────────
    ("zoho.eu", _ZOHO_EU), ("zoho.in", _ZOHO_IN), ("zoho.com.au", _ZOHO_AU),
    ("zoho.com", _ZOHO), ("zoho", _ZOHO),
    # ── Yandex / Mail.ru ─────────────────────────────────────────────────────
    ("yandex.net", _YANDEX), ("yandex.ru", _YANDEX), ("yandex.com", _YANDEX),
    ("yandex", _YANDEX), ("mail.ru", _MAILRU),
    # ── Apple iCloud ─────────────────────────────────────────────────────────
    ("icloud.com", _APPLE), ("me.com", _APPLE), ("mail.me.com", _APPLE),
    # ── GoDaddy / PrivateEmail ───────────────────────────────────────────────
    ("secureserver.net", _GODADDY), ("privateemail.com", _PRIVATE),
    ("registrar-servers.com", _PRIVATE),
    # ── Fastmail ─────────────────────────────────────────────────────────────
    ("fastmail.com", _FASTMAIL), ("fastmail.fm", _FASTMAIL),
    # ── China: Tencent / NetEase ─────────────────────────────────────────────
    ("qq.com", _QQ), ("foxmail.com", _QQ),
    ("163.com", _163), ("126.com", _126), ("yeah.net", _YEAH),
    # ── Korea ────────────────────────────────────────────────────────────────
    ("naver.com", _NAVER), ("daum.net", _DAUM), ("hanmail.net", _DAUM),
    # ── IONOS / 1&1 ──────────────────────────────────────────────────────────
    ("ionos.com", _IONOS), ("ionos.de", _IONOS), ("1und1.de", _IONOS),
    ("ionos", _IONOS), ("1und1", _IONOS),
    # ── French ISPs ──────────────────────────────────────────────────────────
    ("free.fr", _FREE), ("laposte.net", _LAPoste),
    ("orange.fr", _ORANGE), ("sfr.fr", _SFR),
    # ── AOL ──────────────────────────────────────────────────────────────────
    ("aol.com", _AOL), ("aim.com", _AOL),
]

# ─────────────────────────────────────────────────────────────────────────────
# Built-in DNS MX resolver (UDP, timeout-bounded, no dependencies)
# ─────────────────────────────────────────────────────────────────────────────

_DNS_PORT = 53
_DNS_TIMEOUT = 2.5
_PUBLIC_RESOLVERS = ("8.8.8.8", "1.1.1.1", "9.9.9.9")
_dns_lock = threading.Lock()
_nameservers: list[str] | None = None
_have_dnspython: bool | None = None


def _have_dns_module() -> bool:
    global _have_dnspython
    if _have_dnspython is None:
        try:
            import dns.resolver  # type: ignore  # noqa: F401
            _have_dnspython = True
        except Exception:
            _have_dnspython = False
    return _have_dnspython


def _system_nameservers() -> list[str]:
    """Nameservers from /etc/resolv.conf (POSIX) with public fallback."""
    global _nameservers
    with _dns_lock:
        if _nameservers is not None:
            return _nameservers
        servers: list[str] = []
        for path in ("/etc/resolv.conf", "/run/systemd/resolve/resolv.conf"):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        line = line.strip()
                        if line.startswith("nameserver"):
                            parts = line.split()
                            if len(parts) >= 2 and ":" not in parts[1]:
                                servers.append(parts[1])
            except OSError:
                continue
            if servers:
                break
        # keep system resolvers first, public ones only as a last resort
        seen: set[str] = set()
        ordered = [s for s in servers if not (s in seen or seen.add(s))]
        ordered += [s for s in _PUBLIC_RESOLVERS if s not in seen]
        _nameservers = ordered[:6]
        return _nameservers


def _encode_name(name: str) -> bytes:
    out = b""
    for label in name.rstrip(".").split("."):
        if not label:
            continue
        try:
            raw = label.encode("idna")
        except Exception:
            raw = label.encode("utf-8", "replace")
        if len(raw) > 63:
            raw = raw[:63]
        out += bytes([len(raw)]) + raw
    return out + b"\x00"


def _decode_name(data: bytes, offset: int) -> tuple[str, int]:
    """Decode a (possibly compressed) DNS name; returns (name, next_offset)."""
    labels: list[str] = []
    end: int | None = None
    jumped = False
    while True:
        if offset >= len(data):
            raise ValueError("truncated DNS name")
        length = data[offset]
        if length == 0:
            offset += 1
            if end is None:
                end = offset
            break
        if length & 0xC0 == 0xC0:
            if offset + 1 >= len(data):
                raise ValueError("truncated DNS pointer")
            ptr = ((length & 0x3F) << 8) | data[offset + 1]
            if end is None:
                end = offset + 2
            offset = ptr
            jumped = True
            continue
        offset += 1
        if offset + length > len(data):
            raise ValueError("truncated DNS label")
        labels.append(data[offset:offset + length].decode("latin-1", "replace"))
        offset += length
    return ".".join(labels), (end if jumped and end is not None else offset)


def _build_query(domain: str, qid: int, qtype: int = 15) -> bytes:
    header = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)   # RD=1
    question = _encode_name(domain) + struct.pack(">HH", qtype, 1)
    return header + question


def _parse_mx(data: bytes, qid: int) -> list[tuple[int, str]]:
    if len(data) < 12:
        raise ValueError("DNS response too short")
    rid, flags, qd, an, _ns, _ar = struct.unpack(">HHHHHH", data[:12])
    if rid != qid:
        raise ValueError("DNS response id mismatch")
    if flags & 0x0200:
        raise ValueError("DNS response truncated")
    rcode = flags & 0x000F
    if rcode == 3:                      # NXDOMAIN
        return []
    if rcode != 0:
        raise ValueError(f"DNS error rcode={rcode}")
    offset = 12
    for _ in range(qd):
        _name, offset = _decode_name(data, offset)
        offset += 4
    answers: list[tuple[int, str]] = []
    for _ in range(an):
        _name, offset = _decode_name(data, offset)
        if offset + 10 > len(data):
            raise ValueError("truncated DNS record")
        rtype, _rclass, _ttl, rdlen = struct.unpack(">HHIH", data[offset:offset + 10])
        offset += 10
        rdata_start = offset
        offset += rdlen
        if offset > len(data):
            raise ValueError("truncated DNS rdata")
        if rtype == 15 and rdlen >= 3:                      # MX
            pref = struct.unpack(">H", data[rdata_start:rdata_start + 2])[0]
            exch, _ = _decode_name(data, rdata_start + 2)
            exch = exch.rstrip(".").lower()
            if exch:
                answers.append((pref, exch))
    answers.sort(key=lambda x: x[0])
    return answers


def _udp_query(server: str, packet: bytes, timeout: float) -> bytes:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.sendto(packet, (server, _DNS_PORT))
        data, _addr = sock.recvfrom(4096)
    return data


def _tcp_query(server: str, packet: bytes, timeout: float) -> bytes:
    with socket.create_connection((server, _DNS_PORT), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(struct.pack(">H", len(packet)) + packet)
        header = _recv_exact(sock, 12)
        length = struct.unpack(">H", header[:2])[0]
        return _recv_exact(sock, length)


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ValueError("connection closed")
        buf += chunk
    return buf


def _builtin_mx_lookup(domain: str, timeout: float = _DNS_TIMEOUT) -> list[str]:
    """MX lookup using raw DNS packets — no third-party dependencies."""
    qid = random.randint(0, 0xFFFF)
    packet = _build_query(domain, qid, qtype=15)
    last_error: Exception | None = None
    for server in _system_nameservers():
        try:
            data = _udp_query(server, packet, timeout)
            try:
                answers = _parse_mx(data, qid)
            except ValueError as exc:                       # TC=1 → retry over TCP
                if "truncated" in str(exc):
                    data = _tcp_query(server, packet, timeout)
                    answers = _parse_mx(data, qid)
                else:
                    raise
            return [exch for _pref, exch in answers]
        except Exception as exc:                            # try next resolver
            last_error = exc
            continue
    if last_error is not None:
        logger.debug("MX lookup failed for %s: %s", domain, last_error)
    return []


def _mx_lookup(domain: str, timeout: float = _DNS_TIMEOUT) -> list[str]:
    """MX lookup — uses dnspython when available, else the built-in resolver."""
    if _have_dns_module():
        try:
            import dns.resolver  # type: ignore
            answers = dns.resolver.resolve(
                domain, "MX", lifetime=timeout, search=False)
            return [
                str(r.exchange).rstrip(".").lower()
                for r in sorted(answers, key=lambda x: x.preference)
            ]
        except Exception:
            return _builtin_mx_lookup(domain, timeout)
    return _builtin_mx_lookup(domain, timeout)


# ─────────────────────────────────────────────────────────────────────────────
# MX fingerprint → well-known servers
# ─────────────────────────────────────────────────────────────────────────────

def _fp_matches(mx: str, key: str) -> bool:
    if mx == key or mx.endswith("." + key):
        return True
    return key in mx.split(".")


def _derive_from_mx(mx_hosts: list[str]) -> list[ServerConfig] | None:
    """Map MX hosts to provider servers.

    Returns ``None`` when nothing matched (unknown provider) and a list —
    possibly empty — when the provider is recognised (empty = no IMAP/POP3).
    """
    for mx in mx_hosts:
        for key, servers in _MX_FINGERPRINTS:
            if _fp_matches(mx, key):
                return list(servers) if servers is not None else []
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Candidate generation + concurrent probing
# ─────────────────────────────────────────────────────────────────────────────

IMAP_PREFIXES = ["imap", "mail", "imap-mail", "imap4", "secureimap",
                 "imapmail", "mx", "mobile", "incoming"]
POP3_PREFIXES = ["pop", "pop3", "pop-mail", "securepop", "popmail", "mail"]


def _resolve(hostname: str) -> bool:
    try:
        socket.getaddrinfo(hostname, None)
        return True
    except Exception:
        return False


def _probe_imap_ssl(host: str, port: int = 993, timeout: float = 6.0) -> bool:
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                return bool(ssock.recv(512))
    except Exception:
        return False


def _probe_pop3_ssl(host: str, port: int = 995, timeout: float = 6.0) -> bool:
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                return b"+OK" in ssock.recv(512)
    except Exception:
        return False


def _probe_imap(host: str, port: int = 143, timeout: float = 6.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            return bool(sock.recv(512))
    except Exception:
        return False


def _probe_pop3(host: str, port: int = 110, timeout: float = 6.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            return b"+OK" in sock.recv(512)
    except Exception:
        return False


def _probe_config(cfg: ServerConfig, timeout: float) -> bool:
    if cfg.protocol == Protocol.IMAP_SSL:
        return _probe_imap_ssl(cfg.host, cfg.port, timeout)
    if cfg.protocol == Protocol.POP3_SSL:
        return _probe_pop3_ssl(cfg.host, cfg.port, timeout)
    if cfg.protocol == Protocol.IMAP:
        return _probe_imap(cfg.host, cfg.port, timeout)
    if cfg.protocol == Protocol.POP3:
        return _probe_pop3(cfg.host, cfg.port, timeout)
    return False


def _build_candidates(domain: str, mx_hosts: list[str],
                      aggressive: bool) -> list[ServerConfig]:
    """Derive candidate mail hosts from the domain itself and its MX hosts."""
    bases: list[str] = [domain]
    for mx in mx_hosts:
        if not mx or mx == domain:
            continue
        bases.append(mx)
        parts = mx.split(".")
        if len(parts) >= 3:                 # mx1.provider.com → provider.com
            bases.append(".".join(parts[1:]))
    # dedupe, keep order, cap the number of bases we probe
    bases = list(dict.fromkeys(bases))[:4]

    seen: set[tuple[str, int]] = set()
    out: list[ServerConfig] = []

    def add(host: str, port: int, proto: Protocol) -> None:
        if (host, port) in seen or len(out) >= 24:
            return
        seen.add((host, port))
        out.append(ServerConfig(host, port, proto, len(out) + 1))

    for base in bases:
        add(f"imap.{base}", 993, Protocol.IMAP_SSL)
        add(f"mail.{base}", 993, Protocol.IMAP_SSL)
        add(f"pop.{base}", 995, Protocol.POP3_SSL)
        add(f"pop3.{base}", 995, Protocol.POP3_SSL)
        if base != domain:
            add(base, 993, Protocol.IMAP_SSL)
            add(base, 995, Protocol.POP3_SSL)

    if aggressive:
        for base in bases[:2]:
            add(f"mail.{base}", 143, Protocol.IMAP)
            add(f"imap.{base}", 143, Protocol.IMAP)
            add(f"pop.{base}", 110, Protocol.POP3)
            add(base, 143, Protocol.IMAP)
    return out


def _probe_all(candidates: list[ServerConfig],
               timeout: float) -> list[ServerConfig]:
    """Probe candidates concurrently; return the ones that answered."""
    if not candidates:
        return []
    probe_timeout = max(2.0, min(timeout, 6.0))
    verified: list[ServerConfig] = []
    max_workers = min(12, len(candidates))
    try:
        with ThreadPoolExecutor(max_workers=max_workers,
                                thread_name_prefix="probe") as pool:
            futures = {
                pool.submit(_probe_config, cfg, probe_timeout): cfg
                for cfg in candidates
            }
            for fut in as_completed(futures, timeout=probe_timeout + 4.0):
                cfg = futures[fut]
                try:
                    if fut.result():
                        verified.append(cfg)
                except Exception:
                    continue
    except Exception:
        # as_completed timeout → keep whatever we managed to verify
        pass
    verified.sort(key=lambda c: c.priority)
    return verified


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

_cache: dict[str, tuple[float, list[ServerConfig]]] = {}
_cache_lock = threading.Lock()
POSITIVE_TTL = 3600.0     # successful detection is reused for 1 hour
NEGATIVE_TTL = 900.0      # "nothing found" is retried after 15 minutes


def clear_cache() -> None:
    with _cache_lock:
        _cache.clear()


def _cache_get(domain: str) -> list[ServerConfig] | None:
    now = time.monotonic()
    with _cache_lock:
        entry = _cache.get(domain)
        if entry and entry[0] > now:
            return list(entry[1])
    return None


def _cache_put(domain: str, servers: list[ServerConfig]) -> None:
    ttl = POSITIVE_TTL if servers else NEGATIVE_TTL
    with _cache_lock:
        if len(_cache) > 10_000:
            _cache.clear()
        _cache[domain] = (time.monotonic() + ttl, list(servers))


def detect_servers(domain: str,
                   aggressive: bool = True,
                   timeout: float = 8.0) -> list[ServerConfig]:
    """Return the best IMAP/POP3 servers for *domain* (possibly empty)."""
    domain = domain.lower().strip()
    if not domain or "@" in domain:
        return []

    # 1) provider database / regional aliases — instant, no network
    if is_known_domain(domain):
        known = get_servers_for_domain(domain)
        if known:
            return list(known)
        if has_no_imap(domain):
            return []

    # 2) cached detection result
    cached = _cache_get(domain)
    if cached is not None:
        return cached

    # 3) MX lookup
    mx = _mx_lookup(domain, timeout=min(timeout, 4.0)) if _resolve_mx_pref(domain) else []

    # 4) MX fingerprints (well-known providers — no probing needed)
    derived = _derive_from_mx(mx) if mx else None
    if derived is not None:
        _cache_put(domain, derived)
        return list(derived)

    # Subdomain without its own MX → try the parent domain once.
    if not mx and domain.count(".") >= 2:
        parent = domain.split(".", 1)[1]
        if parent != domain and is_known_domain(parent):
            parent_servers = get_servers_for_domain(parent)
            if parent_servers:
                _cache_put(domain, parent_servers)
                return list(parent_servers)
        if not is_known_domain(parent):
            pmx = _mx_lookup(parent, timeout=min(timeout, 4.0))
            derived = _derive_from_mx(pmx) if pmx else None
            if derived is not None:
                _cache_put(domain, derived)
                return list(derived)
            mx = pmx or mx

    # 5) build candidates and probe them concurrently
    candidates = _build_candidates(domain, mx, aggressive)
    if not aggressive:
        verified = [c for c in candidates if _resolve(c.host)]
    else:
        verified = _probe_all(candidates, timeout)
    _cache_put(domain, verified)
    return list(verified)


def _resolve_mx_pref(domain: str) -> bool:
    """Cheap guard: skip MX lookup for syntactically invalid names."""
    labels = domain.split(".")
    return all(labels) and 1 < len(labels) <= 6 and len(domain) <= 253


def test_server_connection(server: ServerConfig,
                           timeout: float = 10.0) -> tuple[bool, str]:
    """Probe a single server and return (ok, human readable message)."""
    try:
        ok = _probe_config(server, timeout)
        status = "OK ✅" if ok else "No response ❌"
        return ok, f"{server.protocol.name}  {server.host}:{server.port}  →  {status}"
    except Exception as e:
        return False, f"{server.host}:{server.port}  →  Error: {e}"
