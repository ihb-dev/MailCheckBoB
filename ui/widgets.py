"""Custom UI widgets."""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0",
                 color: str = "#58a6ff", parent=None):
        super().__init__(parent)
        self._color = color
        self._apply_style()
        self.setMinimumWidth(120)
        self.setFixedHeight(88)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        self.title_lbl = QLabel(title.upper())
        self.title_lbl.setStyleSheet(
            "font-size: 10px; color: #8b949e; font-weight: bold; "
            "letter-spacing: 1px; border: none; background: transparent;")
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.title_lbl.setFixedHeight(16)

        self.value_lbl = QLabel(value)
        self._apply_value_style()
        self.value_lbl.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        layout.addWidget(self.title_lbl)
        layout.addWidget(self.value_lbl, 1)

    def _apply_style(self):
        self.setObjectName("statCard")
        self.setStyleSheet(f"""
            QFrame#statCard {{
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 12px;
                border-bottom: 3px solid {self._color};
            }}
        """)

    def _apply_value_style(self):
        self.value_lbl.setObjectName("statValue")
        self.value_lbl.setStyleSheet(f"color: {self._color}; font-size: 24px; font-weight: bold; border: none; background: transparent;")
        self.title_lbl.setObjectName("statLabel")
        self.title_lbl.setStyleSheet("font-size: 11px; color: #8b949e; text-transform: uppercase; letter-spacing: 1px; border: none; background: transparent;")

    def set_value(self, val):
        self.value_lbl.setText(str(val))

    def set_color(self, color: str):
        self._color = color
        self._apply_style()
        self._apply_value_style()