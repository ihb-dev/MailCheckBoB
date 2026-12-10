"""Data models."""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional
import time


class CheckStatus(Enum):
    PENDING  = auto()
    CHECKING = auto()
    VALID    = auto()
    INVALID  = auto()
    ERROR    = auto()
    FOUND    = auto()


class Protocol(Enum):
    IMAP_SSL = auto()
    IMAP     = auto()
    POP3_SSL = auto()
    POP3     = auto()


class LogLevel(Enum):
    INFO    = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR   = "ERROR"
    DEBUG   = "DEBUG"


@dataclass
class ServerConfig:
    host:     str
    port:     int
    protocol: Protocol
    priority: int = 0


@dataclass
class CheckResult:
    email:          str
    password:       str
    status:         CheckStatus
    protocol_used:  Optional[Protocol]        = None
    server_used:    Optional[str]             = None
    inbox_count:    int                       = 0
    keyword_matches: int                      = 0
    keywords_found: dict                      = field(default_factory=dict)
    summary:        str                       = ""
    error_message:  str                       = ""
    check_time:     float                     = 0.0
    timestamp:      float                     = field(default_factory=time.time)


@dataclass
class Stats:
    total:      int   = 0
    checked:    int   = 0
    valid:      int   = 0
    invalid:    int   = 0
    errors:     int   = 0
    found:      int   = 0
    start_time: float = 0.0
    cpm:        float = 0.0

    def reset(self):
        self.total      = 0
        self.checked    = 0
        self.valid      = 0
        self.invalid    = 0
        self.errors     = 0
        self.found      = 0
        self.start_time = time.time()
        self.cpm        = 0.0

    def update_cpm(self):
        elapsed = time.time() - self.start_time
        if elapsed > 0:
            self.cpm = round((self.checked / elapsed) * 60, 1)

    def copy(self) -> "Stats":
        """Thread-safe snapshot of the current counters."""
        return Stats(
            total=self.total, checked=self.checked, valid=self.valid,
            invalid=self.invalid, errors=self.errors, found=self.found,
            start_time=self.start_time, cpm=self.cpm,
        )