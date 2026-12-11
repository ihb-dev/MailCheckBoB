#!/usr/bin/env python3
"""Ultimate Mail Checker Pro — Legendary Edition"""

import sys
import os
import logging
from logging.handlers import RotatingFileHandler

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        RotatingFileHandler(
            os.path.join(PROJECT_ROOT, "checker.log"), maxBytes=2_000_000, backupCount=3, encoding="utf-8"
        ),
    ],
)


def main():
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont
    from ui.styles import apply_dark_palette, ULTRA_STYLESHEET

    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    apply_dark_palette(app)
    app.setStyleSheet(ULTRA_STYLESHEET)
    app.setApplicationName("Ultimate Mail Checker Pro")
    app.setApplicationVersion("3.0.0")

    font = QFont("Segoe UI", 10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)

    from ui.main_window import MainWindow

    window = MainWindow()
    window.show()

    ret = app.exec()

    # Cleanup heartbeats on exit
    for f in [".ui_heartbeat", ".engine_heartbeat", ".session_state"]:
        if os.path.exists(f) and f != ".session_state":  # Keep session state for next run if needed
            try:
                os.remove(f)
            except Exception:
                pass

    sys.exit(ret)


if __name__ == "__main__":
    main()
