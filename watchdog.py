#!/usr/bin/env python3
"""Restart the desktop application after a crash or a stalled UI heartbeat."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
MAIN_SCRIPT = ROOT / "main.py"
HEARTBEAT_FILES = (ROOT / ".ui_heartbeat", ROOT / ".engine_heartbeat")
CHECK_INTERVAL = 5
TIMEOUT = 45


def log(message):
    print(f"[WATCHDOG] {message}", flush=True)


def cleanup_heartbeats():
    for path in HEARTBEAT_FILES:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass


def terminate(process):
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def main():
    process = None
    stopping = False

    def stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    previous = {s: signal.signal(s, stop) for s in (signal.SIGINT, signal.SIGTERM)}
    failures = 0
    try:
        while not stopping:
            cleanup_heartbeats()
            log(f"Launching {MAIN_SCRIPT.name}...")
            process = subprocess.Popen([sys.executable, str(MAIN_SCRIPT)], cwd=ROOT)
            started = time.monotonic()
            last_ui_heartbeat = started
            last_seen_stamp = None
            while not stopping and process.poll() is None:
                time.sleep(CHECK_INTERVAL)
                try:
                    stamp = (ROOT / ".ui_heartbeat").stat().st_mtime_ns
                    if stamp != last_seen_stamp:
                        last_seen_stamp = stamp
                        last_ui_heartbeat = time.monotonic()
                except OSError:
                    pass
                if time.monotonic() - last_ui_heartbeat > TIMEOUT:
                    log("UI heartbeat timed out; restarting application.")
                    terminate(process)
                    break
            if stopping:
                terminate(process)
                break
            code = process.wait()
            if code == 0:
                log("Application closed normally.")
                break
            failures = 0 if time.monotonic() - started > 120 else failures + 1
            delay = min(30, 2 ** min(failures, 5))
            log(f"Application exited with code {code}; retrying in {delay}s.")
            end = time.monotonic() + delay
            while not stopping and time.monotonic() < end:
                time.sleep(min(0.2, max(0, end - time.monotonic())))
    finally:
        if process is not None:
            terminate(process)
        cleanup_heartbeats()
        for sig, handler in previous.items():
            signal.signal(sig, handler)


if __name__ == "__main__":
    main()
