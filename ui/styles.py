"""Ultra Pro Dark Theme - Cyber Aesthetic with Proper Dark Table Rows."""

from PyQt6.QtGui import QPalette, QColor


def apply_dark_palette(target) -> None:
    """Apply a dark QPalette so Qt never falls back to white AlternatingRowColors."""
    palette = QPalette()
    bg_dark = QColor("#070b12")
    bg_base = QColor("#0b1019")
    bg_alt = QColor("#111927")
    bg_panel = QColor("#0f1724")
    text_main = QColor("#e2e8f0")
    text_muted = QColor("#94a3b8")
    accent = QColor("#00f2ff")
    selection_bg = QColor("#1e3a5f")

    palette.setColor(QPalette.ColorRole.Window, bg_dark)
    palette.setColor(QPalette.ColorRole.WindowText, text_main)
    palette.setColor(QPalette.ColorRole.Base, bg_base)
    palette.setColor(QPalette.ColorRole.AlternateBase, bg_alt)
    palette.setColor(QPalette.ColorRole.ToolTipBase, bg_panel)
    palette.setColor(QPalette.ColorRole.ToolTipText, text_main)
    palette.setColor(QPalette.ColorRole.Text, text_main)
    palette.setColor(QPalette.ColorRole.PlaceholderText, text_muted)
    palette.setColor(QPalette.ColorRole.Button, bg_panel)
    palette.setColor(QPalette.ColorRole.ButtonText, text_main)
    palette.setColor(QPalette.ColorRole.BrightText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Link, accent)
    palette.setColor(QPalette.ColorRole.Highlight, selection_bg)
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    target.setPalette(palette)


ULTRA_STYLESHEET = """
QWidget {
    background-color: #070b12;
    color: #cbd5e1;
    font-family: 'Segoe UI', 'Roboto', 'Inter', sans-serif;
    font-size: 13px;
}

QMainWindow, QDialog {
    background-color: #070b12;
}

/* Sidebar Styling */
QFrame#sidebar {
    background-color: #0b1019;
    border-right: 1px solid #1e293b;
    min-width: 215px;
    max-width: 215px;
}

QLabel#sidebarTitle {
    color: #00f2ff;
    font-size: 20px;
    font-weight: 900;
    padding: 24px 12px;
    letter-spacing: 2px;
    background: transparent;
}

QPushButton#navBtn {
    background-color: transparent;
    border: none;
    border-left: 3px solid transparent;
    border-radius: 0px;
    padding: 14px 22px;
    text-align: left;
    font-weight: 700;
    color: #94a3b8;
    font-size: 12px;
    letter-spacing: 1px;
}

QPushButton#navBtn:hover {
    background-color: #111927;
    color: #38bdf8;
}

QPushButton#navBtn[active="true"] {
    background-color: #132036;
    color: #00f2ff;
    border-left: 3px solid #00f2ff;
}

/* Top MailViewer Quick Bar */
QFrame#topMailViewerBar {
    background-color: #0d1522;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 4px 8px;
}

/* Dashboard Cards */
QFrame#statCard {
    background-color: #0d1420;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 16px;
}

QLabel#statValue {
    font-size: 26px;
    font-weight: 800;
    color: #ffffff;
}

QLabel#statLabel {
    font-size: 10px;
    color: #94a3b8;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 1.5px;
}

/* Main Content Area */
QStackedWidget {
    background-color: #070b12;
    padding: 4px;
}

QGroupBox {
    background-color: #0b1019;
    border: 1px solid #1e293b;
    border-radius: 8px;
    margin-top: 22px;
    padding-top: 18px;
    font-weight: 800;
    color: #00f2ff;
    text-transform: uppercase;
    letter-spacing: 1px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 10px;
    left: 14px;
    background-color: #070b12;
    border-radius: 4px;
}

/* Controls & Buttons */
QPushButton {
    background-color: #162032;
    border: 1px solid #26354d;
    border-radius: 6px;
    padding: 8px 16px;
    color: #e2e8f0;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 11px;
}

QPushButton:hover {
    background-color: #1e2d45;
    border-color: #38bdf8;
    color: #ffffff;
}

QPushButton:disabled {
    background-color: #0d131f;
    border-color: #172030;
    color: #475569;
}

QPushButton#actionBtn {
    background-color: #00f2ff;
    color: #05070a;
    border: none;
    font-weight: 800;
}

QPushButton#actionBtn:hover {
    background-color: #38f8ff;
}

QPushButton#actionBtn:disabled {
    background-color: #164e63;
    color: #64748b;
}

QPushButton#mailviewerBtn {
    background-color: #0284c7;
    color: #ffffff;
    border: 1px solid #38bdf8;
    font-weight: 800;
}

QPushButton#mailviewerBtn:hover {
    background-color: #0369a1;
    border-color: #7dd3fc;
}

QPushButton#pauseBtn {
    background-color: #eab308;
    color: #05070a;
    border: none;
    font-weight: 800;
}

QPushButton#pauseBtn:hover {
    background-color: #facc15;
}

QPushButton#pauseBtn:disabled {
    background-color: #422006;
    color: #713f12;
}

QPushButton#stopBtn {
    background-color: #ef4444;
    color: #ffffff;
    border: none;
    font-weight: 800;
}

QPushButton#stopBtn:hover {
    background-color: #f87171;
}

QPushButton#stopBtn:disabled {
    background-color: #450a0a;
    color: #7f1d1d;
}

/* Inputs */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #0b1019;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
    selection-background-color: #0284c7;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #00f2ff;
    background-color: #0e1624;
}

/* ComboBox */
QComboBox {
    background-color: #0b1019;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 5px 10px;
    color: #e2e8f0;
    font-weight: 600;
}

QComboBox:hover {
    border-color: #38bdf8;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox QAbstractItemView {
    background-color: #0d1422;
    border: 1px solid #1e293b;
    color: #e2e8f0;
    selection-background-color: #1e3a5f;
    selection-color: #ffffff;
    outline: none;
}

/* CheckBox */
QCheckBox {
    spacing: 8px;
    color: #cbd5e1;
    background: transparent;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #334155;
    background-color: #0b1019;
}

QCheckBox::indicator:checked {
    background-color: #00f2ff;
    border-color: #00f2ff;
}

/* Tables - Fixed Alternating Row Colors (No White Stripes!) */
QTableWidget, QTableView {
    background-color: #0b1019;
    alternate-background-color: #111927;
    color: #e2e8f0;
    border: 1px solid #1e293b;
    border-radius: 6px;
    gridline-color: #162032;
    selection-background-color: #1e3a5f;
    selection-color: #ffffff;
    outline: none;
}

QHeaderView::section {
    background-color: #131d2e;
    padding: 10px 12px;
    font-weight: 800;
    color: #7dd3fc;
    border: none;
    border-bottom: 2px solid #1e293b;
    border-right: 1px solid #1a2639;
    text-transform: uppercase;
    font-size: 11px;
}

QTableWidget::item, QTableView::item {
    background-color: #0b1019;
    color: #e2e8f0;
    padding: 6px 10px;
    border-bottom: 1px solid #141e2e;
}

QTableWidget::item:alternate, QTableView::item:alternate {
    background-color: #111927;
    color: #e2e8f0;
}

QTableWidget::item:selected, QTableView::item:selected {
    background-color: #1e3a5f;
    color: #ffffff;
}

QTableWidget::item:hover, QTableView::item:hover {
    background-color: #17253b;
}

QTableCornerButton::section {
    background-color: #131d2e;
    border: none;
}

/* Lists (MailViewer Folders & Messages) */
QListWidget {
    background-color: #0b1019;
    alternate-background-color: #111927;
    border: 1px solid #1e293b;
    border-radius: 6px;
    color: #e2e8f0;
    outline: none;
}

QListWidget::item {
    padding: 8px 10px;
    border-bottom: 1px solid #151f30;
    color: #e2e8f0;
}

QListWidget::item:alternate {
    background-color: #111927;
}

QListWidget::item:selected {
    background-color: #1e3a5f;
    color: #ffffff;
    border-left: 3px solid #00f2ff;
}

QListWidget::item:hover {
    background-color: #162235;
}

/* Menus & Status Bar */
QMenuBar {
    background-color: #0b1019;
    color: #cbd5e1;
    border-bottom: 1px solid #1e293b;
}

QMenuBar::item:selected {
    background-color: #162032;
    color: #00f2ff;
}

QMenu {
    background-color: #0d1422;
    border: 1px solid #1e293b;
    color: #e2e8f0;
    padding: 4px;
}

QMenu::item {
    padding: 6px 24px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #1e3a5f;
    color: #00f2ff;
}

QStatusBar {
    background-color: #0b1019;
    color: #94a3b8;
    border-top: 1px solid #1e293b;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #1e293b;
    background-color: #0b1019;
    height: 10px;
    border-radius: 4px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background-color: #00f2ff;
    border-radius: 3px;
}

/* ScrollBars - Easy to grab and smooth */
QScrollBar:vertical {
    border: none;
    background: #070b12;
    width: 12px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #26354d;
    min-height: 36px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background: #00f2ff;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #070b12;
    height: 12px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background: #26354d;
    min-width: 36px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background: #00f2ff;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""
