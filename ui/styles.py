"""Ultra Pro Dark Theme - Aggressive Cyber Aesthetic."""

ULTRA_STYLESHEET = """
QWidget {
    background-color: #05070a;
    color: #a0aec0;
    font-family: 'Segoe UI', 'Roboto', 'Inter', sans-serif;
    font-size: 13px;
}

QMainWindow { background-color: #05070a; }

/* Sidebar Styling */
QFrame#sidebar {
    background-color: #0d1117;
    border-right: 1px solid #1f2937;
    min-width: 200px;
    max-width: 200px;
}

QLabel#sidebarTitle {
    color: #00f2ff;
    font-size: 20px;
    font-weight: 900;
    padding: 30px 10px;
    letter-spacing: 2px;
}

QPushButton#navBtn {
    background-color: transparent;
    border: none;
    padding: 15px 25px;
    text-align: left;
    font-weight: 600;
    color: #718096;
    font-size: 12px;
    letter-spacing: 1px;
}

QPushButton#navBtn:hover {
    background-color: #1a202c;
    color: #00f2ff;
}

QPushButton#navBtn[active="true"] {
    background-color: #171923;
    color: #00f2ff;
    border-left: 3px solid #00f2ff;
}

/* Dashboard Cards */
QFrame#statCard {
    background-color: #0d1117;
    border: 1px solid #1f2937;
    border-radius: 4px;
    padding: 20px;
}

QLabel#statValue {
    font-size: 28px;
    font-weight: 800;
    color: #ffffff;
}

QLabel#statLabel {
    font-size: 10px;
    color: #4a5568;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 1.5px;
}

/* Main Content Area */
QStackedWidget {
    background-color: #05070a;
    padding: 10px;
}

QGroupBox {
    border: 1px solid #1f2937;
    border-radius: 4px;
    margin-top: 25px;
    padding-top: 20px;
    font-weight: 800;
    color: #00f2ff;
    text-transform: uppercase;
    letter-spacing: 1px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    left: 15px;
    background-color: #05070a;
}

/* Controls */
QPushButton {
    background-color: #1a202c;
    border: 1px solid #2d3748;
    border-radius: 4px;
    padding: 10px 20px;
    color: #e2e8f0;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 11px;
}

QPushButton:hover {
    background-color: #2d3748;
    border-color: #4a5568;
}

QPushButton#actionBtn {
    background-color: #00f2ff;
    color: #05070a;
    border: none;
}

QPushButton#actionBtn:hover {
    background-color: #33f5ff;
}

QPushButton#pauseBtn {
    background-color: #ecc94b;
    color: #05070a;
    border: none;
}

QPushButton#pauseBtn:hover {
    background-color: #f6e05e;
}

QPushButton#stopBtn {
    background-color: #f56565;
    color: #ffffff;
    border: none;
}

QPushButton#stopBtn:hover {
    background-color: #fc8181;
}

QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #0d1117;
    border: 1px solid #1f2937;
    border-radius: 4px;
    padding: 10px;
    color: #edf2f7;
}

QLineEdit:focus, QTextEdit:focus, QSpinBox:focus {
    border-color: #00f2ff;
}

/* Tables */
QTableWidget {
    background-color: #0d1117;
    border: 1px solid #1f2937;
    gridline-color: #1a202c;
    selection-background-color: #2d3748;
    outline: none;
}

QHeaderView::section {
    background-color: #1a202c;
    padding: 15px;
    font-weight: 800;
    color: #4a5568;
    border: none;
    border-bottom: 1px solid #2d3748;
    text-transform: uppercase;
    font-size: 10px;
}

QTableWidget::item {
    padding: 12px;
    border-bottom: 1px solid #1a202c;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #1f2937;
    background-color: #0d1117;
    height: 12px;
    border-radius: 2px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background-color: #00f2ff;
}

/* ScrollBars */
QScrollBar:vertical {
    border: none;
    background: #05070a;
    width: 6px;
}

QScrollBar::handle:vertical {
    background: #2d3748;
    min-height: 30px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #4a5568;
}
"""
