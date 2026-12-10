"""Main application window."""

import os
import sys
import time
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QPlainTextEdit,
    QTabWidget, QGroupBox, QFileDialog, QSpinBox, QDoubleSpinBox,
    QCheckBox, QProgressBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QMessageBox, QSizePolicy,
    QApplication, QStatusBar, QComboBox, QScrollArea, QMenu,
    QStackedWidget,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QFont, QColor, QTextCursor, QAction, QGuiApplication

from ui.styles       import ULTRA_STYLESHEET
from ui.widgets      import StatCard
from ui.resources    import Icons
from ui.inbox_viewer import InboxViewer

from core.checker         import CheckerEngine
from core.models          import (CheckResult, CheckStatus, Stats,
                                  LogLevel, Protocol)
from core.server_detector import detect_servers, test_server_connection
from core.providers       import get_all_known_domains, get_servers_for_domain


class MainWindow(QMainWindow):

    sig_result       = pyqtSignal(object)
    sig_stats        = pyqtSignal(object)
    sig_log          = pyqtSignal(str, str)
    sig_complete     = pyqtSignal()
    sig_server_found = pyqtSignal(str, object)

    def __init__(self):
        super().__init__()
        self.engine = CheckerEngine()

        self._combo_path   = ""
        self._combo_lines  = []
        self._start_time   = 0.0
        self._result_count = 0

        # Batching & Watchdog
        from collections import deque
        self._result_queue = deque()
        self._log_queue = deque()
        self._ui_update_timer = QTimer(self)
        self._ui_update_timer.timeout.connect(self._process_queues)
        self._ui_update_timer.start(500)

        self._watchdog_timer = QTimer(self)
        self._watchdog_timer.timeout.connect(self._send_heartbeat)
        self._watchdog_timer.start(2000)

        self.setWindowTitle(
            f"{Icons.CROWN} Ultimate Mail Checker Pro — Legendary Edition")
        self.setMinimumSize(1300, 800)
        self.resize(1500, 950)
        self.setStyleSheet(ULTRA_STYLESHEET)

        self._connect_signals()
        self._build_sidebar_ui()
        self._build_menu()
        self._build_status_bar()
        self._setup_timers()

        self._log(LogLevel.INFO, "✅ Application ready.")
        QTimer.singleShot(1000, self._auto_resume)

    def _auto_resume(self):
        if os.path.exists(".session_state"):
            try:
                import json
                with open(".session_state", "r") as f:
                    state = json.load(f)
                
                self._combo_path = state.get("combo_path", "")
                if os.path.exists(self._combo_path):
                    self._load_combo_file(self._combo_path)
                    checked = state.get("checked_count", 0)
                    if checked > 0 and checked < len(self._combo_lines):
                        # Trim the combos to resume
                        self._combo_lines = self._combo_lines[checked:]
                        self._log(LogLevel.INFO, f"🔄 Auto-resuming from index {checked}...")
                        self._start()
            except Exception as e:
                self._log(LogLevel.ERROR, f"Failed to auto-resume: {e}")

    def _send_heartbeat(self):
        try:
            with open(".ui_heartbeat", "w") as f:
                f.write(str(time.time()))
            
            # Save state for auto-resume
            if self.engine.is_running:
                import json
                state = {
                    "combo_path": self._combo_path,
                    "checked_count": self.engine.stats.checked,
                    "keywords": self.engine._keywords,
                    "threads": self.spin_threads.value(),
                    "timeout": self.spin_timeout.value(),
                }
                with open(".session_state", "w") as f:
                    json.dump(state, f)
        except: pass

    def _process_queues(self):
        # 1. Process Results
        if self._result_queue:
            self.tbl_results.setUpdatesEnabled(False)
            count = 0
            while self._result_queue and count < 100:
                res = self._result_queue.popleft()
                self._on_result(res)
                count += 1
            if self.tbl_results.rowCount() > 20000:
                self.tbl_results.setRowCount(10000)
            self.tbl_results.setUpdatesEnabled(True)
            if self.chk_autoscroll.isChecked():
                self.tbl_results.scrollToBottom()
        
        # 2. Process Logs
        if self._log_queue:
            self.log_view.setUpdatesEnabled(False)
            batch = []
            while self._log_queue and len(batch) < 50:
                batch.append(self._log_queue.popleft())
            self.log_view.appendPlainText("\n".join(batch))
            
            # Keep log view from getting too large
            if self.log_view.blockCount() > 2000:
                cursor = self.log_view.textCursor()
                cursor.movePosition(QTextCursor.MoveOperation.Start)
                cursor.movePosition(QTextCursor.MoveOperation.Down, QTextCursor.MoveMode.KeepAnchor, 1000)
                cursor.removeSelectedText()
            
            self.log_view.setUpdatesEnabled(True)
            if self.chk_autoscroll.isChecked():
                c = self.log_view.textCursor()
                c.movePosition(QTextCursor.MoveOperation.End)
                self.log_view.setTextCursor(c)

    def _on_cell_clicked(self, row, col):
        if col == 9: # Action column
            item = self.tbl_results.item(row, 0)
            if item and ("Valid" in item.text() or "Found" in item.text()):
                e = self.tbl_results.item(row, 1).text()
                p = self.tbl_results.item(row, 2).text()
                if e and p:
                    self._open_inbox(e, p)

    def _connect_signals(self):
        # self.sig_result.connect(self._on_result) # No longer direct
        self.sig_stats.connect(self._on_stats)
        self.sig_log.connect(self._on_log_msg)
        self.sig_complete.connect(self._on_complete)
        self.sig_server_found.connect(self._on_server_found)

        self.engine.set_callbacks(
            on_result       = lambda r:    self._result_queue.append(r),
            on_stats_update = lambda s:    self.sig_stats.emit(s),
            on_log          = lambda lv,m: self.sig_log.emit(lv.value, m),
            on_complete     = lambda:      self.sig_complete.emit(),
            on_server_found = lambda d,s:  self.sig_server_found.emit(d, s),
        )

    def _build_menu(self):
        mb = self.menuBar()
        fm = mb.addMenu("&File")
        self._add_action(fm, f"{Icons.FOLDER}  Open Combo",
                         self._browse_combo, "Ctrl+O")
        fm.addSeparator()
        self._add_action(fm, f"{Icons.FOLDER}  Open Results Folder",
                         self._open_results_folder)
        fm.addSeparator()
        self._add_action(fm, f"{Icons.CROSS}  Exit", self.close, "Ctrl+Q")

        tm = mb.addMenu("&Tools")
        self._add_action(tm, f"{Icons.SEARCH}  Server Detector",
                         lambda: self.tabs.setCurrentIndex(2))
        tm.addSeparator()
        self._add_action(tm, f"{Icons.TRASH}  Clear Logs",   self._clear_logs)
        self._add_action(tm, f"{Icons.TRASH}  Clear Results", self._clear_results)

    def _add_action(self, menu, text, slot, shortcut=None):
        a = QAction(text, self)
        if shortcut:
            a.setShortcut(shortcut)
        a.triggered.connect(slot)
        menu.addAction(a)

    def _build_status_bar(self):
        sb = QStatusBar()
        self.setStatusBar(sb)
        sb.showMessage(
            f"{Icons.SHIELD}  Ready  |  Ultimate Mail Checker Pro — Legendary Edition")

    def _setup_timers(self):
        self._detail_timer = QTimer()
        self._detail_timer.setInterval(1000)
        self._detail_timer.timeout.connect(self._refresh_detail_stats)

    def _build_sidebar_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        
        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        title_lbl = QLabel(f"ULTRA\nPOWER")
        title_lbl.setObjectName("sidebarTitle")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        title_lbl.setContentsMargins(25, 0, 0, 0)
        sidebar_layout.addWidget(title_lbl)
        
        self.nav_btns = []
        nav_items = [
            ("DASHBOARD", Icons.CHART),
            ("CHECKER",   Icons.GEAR),
            ("RESULTS",   Icons.TARGET),
            ("SERVERS",   Icons.SERVER),
            ("STATS",     Icons.CHART),
            ("LOGS",      Icons.LOG),
        ]
        
        for i, (text, icon) in enumerate(nav_items):
            btn = QPushButton(f"{icon}  {text}")
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=i: self._switch_view(idx))
            sidebar_layout.addWidget(btn)
            self.nav_btns.append(btn)
            
        sidebar_layout.addStretch()
        
        # Bottom sidebar info
        version_lbl = QLabel("v3.0.0 PRO")
        version_lbl.setStyleSheet("color: #484f58; padding: 20px; font-size: 10px;")
        sidebar_layout.addWidget(version_lbl)
        
        main_layout.addWidget(self.sidebar)
        
        # Content Area
        content_container = QWidget()
        self.content_layout = QVBoxLayout(content_container)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.content_layout.setSpacing(15)
        
        # Top Bar with Start/Stop
        top_bar = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setFixedHeight(4)
        top_bar.addWidget(self.progress, 1)
        
        self.btn_start = QPushButton(f"{Icons.ROCKET} START")
        self.btn_start.setObjectName("actionBtn")
        self.btn_start.clicked.connect(self._start)
        top_bar.addWidget(self.btn_start)

        self.btn_pause = QPushButton(f"{Icons.PAUSE} PAUSE")
        self.btn_pause.setObjectName("pauseBtn")
        self.btn_pause.setEnabled(False)
        self.btn_pause.clicked.connect(self._toggle_pause)
        top_bar.addWidget(self.btn_pause)
        
        self.btn_stop = QPushButton(f"{Icons.STOP} STOP")
        self.btn_stop.setObjectName("stopBtn")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop)
        top_bar.addWidget(self.btn_stop)
        
        self.content_layout.addLayout(top_bar)
        
        # Stacked Widget for Views
        self.stack = QStackedWidget()
        self.stack.addWidget(self._view_dashboard())
        self.stack.addWidget(self._view_checker())
        self.stack.addWidget(self._tab_results())
        self.stack.addWidget(self._tab_servers())
        self.stack.addWidget(self._tab_stats())
        self.stack.addWidget(self._tab_logs())
        
        self.content_layout.addWidget(self.stack)
        main_layout.addWidget(content_container, 1)
        
        self._switch_view(0)

    def _switch_view(self, index):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_btns):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _view_dashboard(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(20)
        
        header_lay = QHBoxLayout()
        header = QLabel("SYSTEM DASHBOARD")
        header.setStyleSheet("font-size: 24px; font-weight: 800; color: #ffffff; letter-spacing: 2px;")
        header_lay.addWidget(header)
        header_lay.addStretch()
        
        self.lbl_status_badge = QLabel("SYSTEM IDLE")
        self.lbl_status_badge.setStyleSheet("""
            background-color: #0d1117; color: #4a5568; 
            padding: 8px 20px; border-radius: 4px; 
            font-weight: 900; font-size: 10px;
            border: 1px solid #1f2937;
            letter-spacing: 2px;
        """)
        header_lay.addWidget(self.lbl_status_badge)
        lay.addLayout(header_lay)
        
        # Stats Grid
        grid = QGridLayout()
        grid.setSpacing(20)
        
        self.sc_total   = StatCard("Total Load", "0", "#94a3b8")
        self.sc_checked = StatCard("Processed",  "0", "#00d4ff")
        self.sc_cpm     = StatCard("Speed (CPM)", "0", "#bc8cff")
        self.sc_valid   = StatCard("Valid Accounts", "0", "#3fb950")
        self.sc_found   = StatCard("Keyword Hits", "0", "#ffd33d")
        self.sc_invalid = StatCard("Invalid/Bad", "0", "#f85149")
        self.sc_errors  = StatCard("Network Errors", "0", "#f0883e")
        
        grid.addWidget(self.sc_total, 0, 0)
        grid.addWidget(self.sc_checked, 0, 1)
        grid.addWidget(self.sc_cpm, 0, 2)
        grid.addWidget(self.sc_valid, 1, 0)
        grid.addWidget(self.sc_found, 1, 1)
        grid.addWidget(self.sc_invalid, 1, 2)
        grid.addWidget(self.sc_errors, 2, 0)
        
        lay.addLayout(grid)
        
        # Quick Info Box
        info_box = QGroupBox("SESSION INFORMATION")
        info_lay = QVBoxLayout(info_box)
        self.lbl_session_info = QLabel("No active session. Load a combo and press START to begin.")
        self.lbl_session_info.setStyleSheet("color: #8b949e; font-size: 13px;")
        info_lay.addWidget(self.lbl_session_info)
        lay.addWidget(info_box)
        
        lay.addStretch()
        return w

    def _view_checker(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        
        header = QLabel("CONFIGURATION")
        header.setStyleSheet("font-size: 24px; font-weight: 800; color: #ffffff; letter-spacing: 2px; margin-bottom: 10px;")
        lay.addWidget(header)
        
        lay.addWidget(self._tab_config())
        return w

    def _toggle_pause(self):
        if self.engine.is_paused:
            self.engine.resume()
            self.btn_pause.setText(f"{Icons.PAUSE}  PAUSE")
        else:
            self.engine.pause()
            self.btn_pause.setText(f"{Icons.ROCKET}  RESUME")

    @staticmethod
    def _make_scrollable(inner: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollArea > QWidget > QWidget { background: transparent; }"
        )
        scroll.setWidget(inner)
        return scroll

    # ─────────────────────────────────────────────────────────────────────────
    # TAB: Config
    # ─────────────────────────────────────────────────────────────────────────

    def _tab_config(self) -> QWidget:
        inner = QWidget()
        vbox  = QVBoxLayout(inner)
        vbox.setSpacing(12)
        vbox.setContentsMargins(12, 12, 12, 12)

        cg = QGroupBox(f"{Icons.FILE}  Combo File")
        ch = QHBoxLayout(cg)
        ch.setSpacing(10)

        self.combo_edit = QLineEdit()
        self.combo_edit.setPlaceholderText(
            "Select your combo file (email:password, one per line)…")
        self.combo_edit.setReadOnly(True)
        self.combo_edit.setMinimumHeight(36)

        btn_browse = QPushButton(f"{Icons.FOLDER}  Browse")
        btn_browse.setFixedSize(130, 36)
        btn_browse.clicked.connect(self._browse_combo)

        self.lbl_count = QLabel("No file loaded")
        self.lbl_count.setStyleSheet("color: #8b949e;")
        self.lbl_count.setFixedWidth(260)
        self.lbl_count.setAlignment(
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        ch.addWidget(self.combo_edit, 1)
        ch.addWidget(btn_browse)
        ch.addWidget(self.lbl_count)
        vbox.addWidget(cg)

        kg = QGroupBox(
            f"{Icons.SEARCH}  Keywords  (one per line — searched in FROM, SUBJECT, BODY)")
        kv = QVBoxLayout(kg)
        kv.setSpacing(6)

        khelp = QLabel(
            "Leave empty to validate logins only. "
            "Matches are saved per-keyword in separate files.")
        khelp.setStyleSheet("color: #8b949e; font-size: 11px;")
        khelp.setWordWrap(True)
        kv.addWidget(khelp)

        self.kw_edit = QTextEdit()
        self.kw_edit.setPlaceholderText(
            "PayPal\nAmazon\nApple\nBank of America\nNetflix\nChase\nWells Fargo")
        self.kw_edit.setFixedHeight(160)
        kv.addWidget(self.kw_edit)
        vbox.addWidget(kg)

        sg = QGroupBox(f"{Icons.GEAR}  Settings")
        grid = QGridLayout(sg)
        grid.setSpacing(12)
        grid.setContentsMargins(12, 20, 12, 12)

        lbl_t = QLabel(f"{Icons.THUNDER}  Threads:")
        lbl_t.setFixedWidth(110)
        grid.addWidget(lbl_t, 0, 0)

        self.spin_threads = QSpinBox()
        self.spin_threads.setRange(1, 500)
        self.spin_threads.setValue(100)
        self.spin_threads.setFixedWidth(120)
        self.spin_threads.setFixedHeight(32)
        grid.addWidget(self.spin_threads, 0, 1)

        lbl_to = QLabel(f"{Icons.CLOCK}  Timeout (s):")
        lbl_to.setFixedWidth(110)
        grid.addWidget(lbl_to, 0, 2)

        self.spin_timeout = QDoubleSpinBox()
        self.spin_timeout.setRange(3.0, 60.0)
        self.spin_timeout.setValue(15.0)
        self.spin_timeout.setSingleStep(1.0)
        self.spin_timeout.setFixedWidth(120)
        self.spin_timeout.setFixedHeight(32)
        grid.addWidget(self.spin_timeout, 0, 3)

        grid.setColumnStretch(4, 1)

        lbl_out = QLabel(f"{Icons.SAVE}  Output Dir:")
        lbl_out.setFixedWidth(110)
        grid.addWidget(lbl_out, 1, 0)

        self.out_dir_edit = QLineEdit("results")
        self.out_dir_edit.setFixedHeight(32)
        grid.addWidget(self.out_dir_edit, 1, 1, 1, 3)

        btn_out = QPushButton(f"{Icons.FOLDER}")
        btn_out.setFixedSize(46, 32)
        btn_out.clicked.connect(self._browse_output)
        grid.addWidget(btn_out, 1, 4)

        self.chk_aggressive = QCheckBox(
            "Aggressive server detection  (probe ports — slower but smarter)")
        self.chk_aggressive.setChecked(True)
        grid.addWidget(self.chk_aggressive, 2, 0, 1, 5)

        self.chk_search = QCheckBox("Search inbox for keywords after successful login")
        self.chk_search.setChecked(True)
        grid.addWidget(self.chk_search, 3, 0, 1, 5)

        vbox.addWidget(sg)
        vbox.addStretch(1)

        return self._make_scrollable(inner)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB: Results
    # ─────────────────────────────────────────────────────────────────────────

    def _tab_results(self) -> QWidget:
        tab = QWidget()
        vbox = QVBoxLayout(tab)
        vbox.setContentsMargins(10, 10, 10, 10)
        vbox.setSpacing(8)

        frow = QHBoxLayout()
        frow.setSpacing(8)

        frow.addWidget(QLabel("Filter:"))
        self.result_filter = QComboBox()
        self.result_filter.addItems(["All", "Valid", "Found", "Invalid", "Errors"])
        self.result_filter.setFixedHeight(32)
        self.result_filter.setFixedWidth(140)
        self.result_filter.currentTextChanged.connect(self._filter_results)
        frow.addWidget(self.result_filter)

        self.results_search = QLineEdit()
        self.results_search.setPlaceholderText("🔍  Search by email…")
        self.results_search.setFixedHeight(32)
        self.results_search.textChanged.connect(self._search_results)
        frow.addWidget(self.results_search, 1)

        self.lbl_result_count = QLabel("0 results")
        self.lbl_result_count.setStyleSheet("color: #8b949e;")
        frow.addWidget(self.lbl_result_count)

        btn_copy = QPushButton(f"{Icons.SAVE}  Copy Selected")
        btn_copy.setFixedHeight(32)
        btn_copy.setToolTip("Copy selected rows as email:password")
        btn_copy.clicked.connect(self._copy_selected_results)
        frow.addWidget(btn_copy)

        btn_export = QPushButton(f"{Icons.EXPORT}  Export")
        btn_export.setFixedHeight(32)
        btn_export.clicked.connect(self._export_results)
        frow.addWidget(btn_export)

        btn_clear = QPushButton(f"{Icons.TRASH}  Clear")
        btn_clear.setFixedHeight(32)
        btn_clear.clicked.connect(self._clear_results)
        frow.addWidget(btn_clear)

        vbox.addLayout(frow)

        self.tbl_results = QTableWidget(0, 10)
        self.tbl_results.setHorizontalHeaderLabels([
            "Status", "Email", "Password", "Protocol",
            "Server", "Inbox", "Keywords Found", "Summary", "Time", "Action",
        ])
        hh = self.tbl_results.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(9, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_results.cellClicked.connect(self._on_cell_clicked)
        self.tbl_results.setAlternatingRowColors(True)
        self.tbl_results.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_results.setSelectionMode(
            QTableWidget.SelectionMode.ExtendedSelection)
        self.tbl_results.setSortingEnabled(False)
        self.tbl_results.verticalHeader().setDefaultSectionSize(36)

        self.tbl_results.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tbl_results.customContextMenuRequested.connect(self._show_result_menu)

        vbox.addWidget(self.tbl_results, 1)
        return tab

    # ─────────────────────────────────────────────────────────────────────────
    # TAB: Server Detector
    # ─────────────────────────────────────────────────────────────────────────

    def _tab_servers(self) -> QWidget:
        inner = QWidget()
        vbox = QVBoxLayout(inner)
        vbox.setContentsMargins(12, 12, 12, 12)
        vbox.setSpacing(10)

        dg = QGroupBox(f"{Icons.SEARCH}  Detect / Test a Domain")
        dh = QHBoxLayout(dg)
        dh.setSpacing(8)

        lbl = QLabel("Domain:")
        lbl.setFixedWidth(60)
        dh.addWidget(lbl)

        self.detect_edit = QLineEdit()
        self.detect_edit.setPlaceholderText("e.g. gmail.com / customcompany.com")
        self.detect_edit.setFixedHeight(32)
        dh.addWidget(self.detect_edit, 1)

        btn_detect = QPushButton(f"{Icons.SEARCH}  Detect")
        btn_detect.setFixedHeight(32)
        btn_detect.clicked.connect(self._detect_server)
        dh.addWidget(btn_detect)

        btn_test = QPushButton(f"{Icons.THUNDER}  Test Ports")
        btn_test.setFixedHeight(32)
        btn_test.clicked.connect(self._test_server)
        dh.addWidget(btn_test)

        vbox.addWidget(dg)

        rg = QGroupBox(f"{Icons.SERVER}  Detection Output")
        rv = QVBoxLayout(rg)
        self.detect_out = QPlainTextEdit()
        self.detect_out.setReadOnly(True)
        self.detect_out.setPlaceholderText("Results appear here…")
        self.detect_out.setMinimumHeight(200)
        rv.addWidget(self.detect_out)
        vbox.addWidget(rg)

        pg = QGroupBox(
            f"{Icons.GLOBE}  Known Provider Database  "
            f"({len(get_all_known_domains())} domains)")
        pv = QVBoxLayout(pg)

        self.tbl_providers = QTableWidget(0, 4)
        self.tbl_providers.setHorizontalHeaderLabels(
            ["Domain", "Server Host", "Port", "Protocol"])
        ph = self.tbl_providers.horizontalHeader()
        ph.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        ph.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_providers.setAlternatingRowColors(True)
        self.tbl_providers.setMinimumHeight(300)
        self._populate_providers()
        pv.addWidget(self.tbl_providers)
        vbox.addWidget(pg, 1)

        return self._make_scrollable(inner)

    def _populate_providers(self):
        rows = []
        for domain in get_all_known_domains():
            for srv in get_servers_for_domain(domain):
                rows.append((domain, srv.host, str(srv.port), srv.protocol.name))
        self.tbl_providers.setRowCount(len(rows))
        for i, (d, h, p, proto) in enumerate(rows):
            self.tbl_providers.setItem(i, 0, QTableWidgetItem(d))
            self.tbl_providers.setItem(i, 1, QTableWidgetItem(h))
            self.tbl_providers.setItem(i, 2, QTableWidgetItem(p))
            self.tbl_providers.setItem(i, 3, QTableWidgetItem(proto))

    # ─────────────────────────────────────────────────────────────────────────
    # TAB: Logs
    # ─────────────────────────────────────────────────────────────────────────

    def _tab_logs(self) -> QWidget:
        tab = QWidget()
        vbox = QVBoxLayout(tab)
        vbox.setContentsMargins(10, 10, 10, 10)
        vbox.setSpacing(8)

        ctrl = QHBoxLayout()
        ctrl.setSpacing(8)

        ctrl.addWidget(QLabel("Level filter:"))
        self.log_filter = QComboBox()
        self.log_filter.addItems(
            ["All", "INFO", "SUCCESS", "WARNING", "ERROR", "DEBUG"])
        self.log_filter.setFixedHeight(32)
        self.log_filter.setFixedWidth(140)
        ctrl.addWidget(self.log_filter)

        self.chk_autoscroll = QCheckBox("Auto-scroll")
        self.chk_autoscroll.setChecked(True)
        ctrl.addWidget(self.chk_autoscroll)
        ctrl.addStretch()

        btn_clr = QPushButton(f"{Icons.TRASH}  Clear")
        btn_clr.setFixedHeight(32)
        btn_clr.clicked.connect(self._clear_logs)
        ctrl.addWidget(btn_clr)

        btn_exp = QPushButton(f"{Icons.EXPORT}  Export")
        btn_exp.setFixedHeight(32)
        btn_exp.clicked.connect(self._export_logs)
        ctrl.addWidget(btn_exp)

        vbox.addLayout(ctrl)

        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(15000)
        vbox.addWidget(self.log_view, 1)

        return tab

    # ─────────────────────────────────────────────────────────────────────────
    # TAB: Statistics
    # ─────────────────────────────────────────────────────────────────────────

    def _tab_stats(self) -> QWidget:
        inner = QWidget()
        vbox = QVBoxLayout(inner)
        vbox.setContentsMargins(12, 12, 12, 12)
        vbox.setSpacing(10)

        rg = QGroupBox(f"{Icons.CHART}  Runtime Statistics")
        grid = QGridLayout(rg)
        grid.setSpacing(14)
        grid.setContentsMargins(12, 20, 12, 12)

        self._slabels: dict[str, QLabel] = {}
        items = [
            ("Elapsed",        "elapsed"),
            ("CPM",            "cpm"),
            ("ETA",            "eta"),
            ("Valid rate",     "valid_rate"),
            ("Found rate",     "found_rate"),
            ("Error rate",     "error_rate"),
            ("Cached domains", "cached"),
            ("Thread count",   "threads"),
        ]
        for i, (title, key) in enumerate(items):
            row, col = divmod(i, 2)
            lbl_t = QLabel(f"{title}:")
            lbl_t.setStyleSheet("color: #8b949e; font-weight: bold;")
            lbl_t.setFixedWidth(140)
            lbl_v = QLabel("—")
            lbl_v.setStyleSheet("color: #c9d1d9; font-size: 14px;")
            self._slabels[key] = lbl_v
            grid.addWidget(lbl_t, row, col * 2)
            grid.addWidget(lbl_v, row, col * 2 + 1)

        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        vbox.addWidget(rg)

        dg = QGroupBox(f"{Icons.SERVER}  Servers Discovered at Runtime")
        dv = QVBoxLayout(dg)
        self.tbl_discovered = QTableWidget(0, 4)
        self.tbl_discovered.setHorizontalHeaderLabels(
            ["Domain", "Server Host", "Port", "Protocol"])
        dh = self.tbl_discovered.horizontalHeader()
        dh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        dh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_discovered.setAlternatingRowColors(True)
        self.tbl_discovered.setMinimumHeight(300)
        dv.addWidget(self.tbl_discovered)
        vbox.addWidget(dg, 1)

        return self._make_scrollable(inner)

    # ─────────────────────────────────────────────────────────────────────────
    # Actions
    # ─────────────────────────────────────────────────────────────────────────

    def _browse_combo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Combo File", "",
            "Text Files (*.txt);;CSV (*.csv);;All Files (*.*)")
        if not path:
            return
        self._load_combo_file(path)

    def _load_combo_file(self, path: str):
        self._combo_path = path
        self.combo_edit.setText(path)

        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                raw = fh.readlines()
            valid = [l.strip() for l in raw
                     if ":" in l.strip() and "@" in l.strip()]
            self._combo_lines = valid
            self.lbl_count.setText(
                f"{Icons.CHECK}  {len(valid):,} valid  ({len(raw):,} lines)")
            self.lbl_count.setStyleSheet("color: #3fb950;")
            self._log(LogLevel.INFO,
                      f"Loaded {len(valid):,} combos from {os.path.basename(path)}")
        except Exception as exc:
            self.lbl_count.setText(f"{Icons.CROSS}  Error loading")
            self.lbl_count.setStyleSheet("color: #f85149;")
            self._log(LogLevel.ERROR, f"Cannot read combo file: {exc}")

    def _browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if d:
            self.out_dir_edit.setText(d)

    def _start(self):
        if not self._combo_path or not self._combo_lines:
            QMessageBox.warning(self, "No Combo", "Please load a combo file first.")
            return

        keywords = [k.strip() for k in
                    self.kw_edit.toPlainText().split("\n") if k.strip()]
        out_dir  = self.out_dir_edit.text().strip() or "results"

        self.engine.configure(
            combos           = self._combo_lines,
            keywords         = keywords,
            threads          = self.spin_threads.value(),
            timeout          = self.spin_timeout.value(),
            aggressive_detect= self.chk_aggressive.isChecked(),
            search_inbox     = self.chk_search.isChecked(),
            output_dir       = out_dir,
        )

        self._start_time   = time.time()
        self._result_count = 0

        self.progress.setRange(0, len(self._combo_lines))
        self.progress.setValue(0)

        for c in (self.sc_total, self.sc_checked, self.sc_valid,
                  self.sc_invalid, self.sc_found, self.sc_errors, self.sc_cpm):
            c.set_value(0)
        self.sc_total.set_value(len(self._combo_lines))

        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_stop.setEnabled(True)

        self.combo_edit.setEnabled(False)
        self.kw_edit.setEnabled(False)
        self.spin_threads.setEnabled(False)
        self.spin_timeout.setEnabled(False)
        
        self.lbl_status_badge.setText("SYSTEM ACTIVE")
        self.lbl_status_badge.setStyleSheet("background-color: #064e3b; color: #34d399; padding: 8px 20px; border-radius: 4px; font-weight: 900; border: 1px solid #059669; letter-spacing: 2px;")
        self.lbl_session_info.setText(f"Active session started at {datetime.now().strftime('%H:%M:%S')}. Threads: {self.spin_threads.value()} | Timeout: {self.spin_timeout.value()}s")

        self._detail_timer.start()
        self.statusBar().showMessage(f"{Icons.THUNDER}  Checking in progress…")
        self._log(LogLevel.INFO,
                  f"{Icons.ROCKET} Started — {len(self._combo_lines):,} combos | "
                  f"{self.spin_threads.value()} threads | "
                  f"{len(keywords)} keywords")

        self.engine.start()

    def _toggle_pause(self):
        if self.engine.is_paused:
            self.engine.resume()
            self.btn_pause.setText(f"{Icons.PAUSE}  PAUSE")
            self.statusBar().showMessage(f"{Icons.THUNDER}  Resumed…")
        else:
            self.engine.pause()
            self.btn_pause.setText(f"{Icons.PLAY}  RESUME")
            self.statusBar().showMessage(f"{Icons.PAUSE}  Paused")

    def _stop(self):
        if QMessageBox.question(
                self, "Stop?", "Stop the checker?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No
        ) != QMessageBox.StandardButton.Yes:
            return
        self.engine.stop()
        self._restore_controls()
        self._detail_timer.stop()
        self.statusBar().showMessage(f"{Icons.STOP}  Stopped by user")
        self._log(LogLevel.WARNING, "Checker stopped by user")

    def _restore_controls(self):
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.btn_pause.setText(f"{Icons.PAUSE}  PAUSE")
        self.combo_edit.setEnabled(True)
        self.kw_edit.setEnabled(True)
        self.spin_threads.setEnabled(True)
        self.spin_timeout.setEnabled(True)

    def _detect_server(self):
        domain = self.detect_edit.text().strip()
        if not domain:
            QMessageBox.warning(self, "No Domain", "Enter a domain first.")
            return

        self.detect_out.clear()
        self.detect_out.appendPlainText(f"🔍 Detecting servers for: {domain}\n")
        QApplication.processEvents()

        try:
            servers = detect_servers(domain, aggressive=True, timeout=10.0)
            if servers:
                self.detect_out.appendPlainText(
                    f"✅ Found {len(servers)} server(s):\n")
                for s in servers:
                    self.detect_out.appendPlainText(
                        f"  {Icons.SERVER}  {s.host}:{s.port}  "
                        f"— {s.protocol.name}  (priority {s.priority})")
            else:
                self.detect_out.appendPlainText(
                    "❌ No servers found for this domain.")
        except Exception as exc:
            self.detect_out.appendPlainText(f"❌ Error: {exc}")

    def _test_server(self):
        domain = self.detect_edit.text().strip()
        if not domain:
            QMessageBox.warning(self, "No Domain", "Enter a domain first.")
            return

        self.detect_out.appendPlainText(f"\n⚡ Testing ports for: {domain}\n")
        QApplication.processEvents()

        servers = detect_servers(domain, aggressive=False)
        if not servers:
            self.detect_out.appendPlainText("No servers to test.")
            return

        for srv in servers:
            QApplication.processEvents()
            ok, msg = test_server_connection(srv, timeout=10.0)
            self.detect_out.appendPlainText(f"  {'✅' if ok else '❌'}  {msg}")

    # ─────────────────────────────────────────────────────────────────────────
    # Inbox / Copy / Menu helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _open_inbox(self, email_addr: str, password: str):
        viewer = InboxViewer(email_addr, password, self)
        viewer.setWindowModality(Qt.WindowModality.NonModal)
        viewer.show()

    def _show_result_menu(self, pos):
        menu = QMenu(self)
        act_copy_combo = menu.addAction(f"{Icons.SAVE}  Copy Email:Password")
        act_copy_email = menu.addAction(f"{Icons.MAIL}  Copy Email Only")
        act_copy_pass  = menu.addAction(f"{Icons.KEY}  Copy Password Only")
        act_copy_row   = menu.addAction(f"{Icons.EXPORT}  Copy Whole Row")
        menu.addSeparator()
        act_open       = menu.addAction(f"{Icons.MAIL}  Open Inbox…")

        rows = sorted({idx.row() for idx in self.tbl_results.selectedIndexes()})
        if not rows:
            return

        chosen = menu.exec(self.tbl_results.viewport().mapToGlobal(pos))
        if not chosen:
            return

        cb = QGuiApplication.clipboard()

        if chosen == act_copy_combo:
            lines = []
            for r in rows:
                e = self.tbl_results.item(r, 1).text() if self.tbl_results.item(r, 1) else ""
                p = self.tbl_results.item(r, 2).text() if self.tbl_results.item(r, 2) else ""
                lines.append(f"{e}:{p}")
            cb.setText("\n".join(lines))

        elif chosen == act_copy_email:
            lines = [self.tbl_results.item(r, 1).text()
                     for r in rows if self.tbl_results.item(r, 1)]
            cb.setText("\n".join(lines))

        elif chosen == act_copy_pass:
            lines = [self.tbl_results.item(r, 2).text()
                     for r in rows if self.tbl_results.item(r, 2)]
            cb.setText("\n".join(lines))

        elif chosen == act_copy_row:
            lines = []
            for r in rows:
                cols = []
                for c in range(self.tbl_results.columnCount() - 1):
                    it = self.tbl_results.item(r, c)
                    cols.append(it.text() if it else "")
                lines.append(" | ".join(cols))
            cb.setText("\n".join(lines))

        elif chosen == act_open:
            r = rows[0]
            e = self.tbl_results.item(r, 1).text() if self.tbl_results.item(r, 1) else ""
            p = self.tbl_results.item(r, 2).text() if self.tbl_results.item(r, 2) else ""
            if e and p and "@" in e:
                self._open_inbox(e, p)

    def _search_results(self, text: str):
        text = text.lower().strip()
        for row in range(self.tbl_results.rowCount()):
            email_item = self.tbl_results.item(row, 1)
            if not email_item:
                self.tbl_results.setRowHidden(row, True)
                continue
            match = (not text) or (text in email_item.text().lower())
            self.tbl_results.setRowHidden(row, not match)

    def _copy_selected_results(self):
        rows = sorted({idx.row() for idx in self.tbl_results.selectedIndexes()})
        if not rows:
            QMessageBox.information(self, "Copy",
                "Select at least one row first.")
            return
        lines = []
        for r in rows:
            e = self.tbl_results.item(r, 1).text() if self.tbl_results.item(r, 1) else ""
            p = self.tbl_results.item(r, 2).text() if self.tbl_results.item(r, 2) else ""
            lines.append(f"{e}:{p}")
        QGuiApplication.clipboard().setText("\n".join(lines))
        self.statusBar().showMessage(
            f"✅  Copied {len(rows)} row(s) to clipboard", 3000)

    # ─────────────────────────────────────────────────────────────────────────
    # Signal slots
    # ─────────────────────────────────────────────────────────────────────────

    @pyqtSlot(object)
    def _on_result(self, result: CheckResult):
        self._result_count += 1
        row = self.tbl_results.rowCount()
        self.tbl_results.setRowCount(row + 1)

        STATUS_MAP = {
            CheckStatus.VALID:   (f"{Icons.VALID}  Valid",    "#3fb950"),
            CheckStatus.FOUND:   (f"{Icons.FOUND}  Found",    "#d29922"),
            CheckStatus.INVALID: (f"{Icons.INVALID}  Invalid","#f85149"),
            CheckStatus.ERROR:   (f"{Icons.ERROR}  Error",    "#f0883e"),
        }
        txt, clr = STATUS_MAP.get(result.status, ("—", "#8b949e"))

        def create_item(text, color=None):
            it = QTableWidgetItem(str(text) if text else "—")
            if color: it.setForeground(QColor(color))
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            return it

        self.tbl_results.setItem(row, 0, create_item(txt, clr))
        self.tbl_results.setItem(row, 1, create_item(result.email))
        self.tbl_results.setItem(row, 2, create_item(result.password))
        
        proto = result.protocol_used.name if result.protocol_used else "—"
        self.tbl_results.setItem(row, 3, create_item(proto))
        self.tbl_results.setItem(row, 4, create_item(result.server_used))
        self.tbl_results.setItem(row, 5, create_item(result.inbox_count))

        if result.keywords_found:
            kw = ", ".join(f"{k}={v}" for k, v in result.keywords_found.items())
        elif result.status == CheckStatus.ERROR and result.error_message:
            kw = f"⚠ {result.error_message[:60]}"
        else:
            kw = "—"
        self.tbl_results.setItem(row, 6, create_item(kw))
        self.tbl_results.setItem(row, 7, create_item(result.summary, "#58a6ff" if result.summary else None))
        self.tbl_results.setItem(row, 8, create_item(f"{result.check_time:.1f}s"))

        if result.status in (CheckStatus.VALID, CheckStatus.FOUND):
            act_item = QTableWidgetItem(f"{Icons.MAIL}  OPEN")
            act_item.setForeground(QColor("#3fb950"))
            act_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            act_item.setFlags(act_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.tbl_results.setItem(row, 9, act_item)
        else:
            act_item = QTableWidgetItem("—")
            act_item.setFlags(act_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.tbl_results.setItem(row, 9, act_item)

        self.lbl_result_count.setText(f"{self._result_count:,} results")

    @pyqtSlot(object)
    def _on_stats(self, stats: Stats):
        self.sc_total.set_value(f"{stats.total:,}")
        self.sc_checked.set_value(f"{stats.checked:,}")
        self.sc_valid.set_value(f"{stats.valid:,}")
        self.sc_invalid.set_value(f"{stats.invalid:,}")
        self.sc_found.set_value(f"{stats.found:,}")
        self.sc_errors.set_value(f"{stats.errors:,}")
        self.sc_cpm.set_value(f"{stats.cpm:.0f}")

        self.progress.setMaximum(max(stats.total, 1))
        self.progress.setValue(stats.checked)
        
        if stats.checked >= stats.total and stats.total > 0:
            self._on_complete()

    @pyqtSlot(str, str)
    def _on_log_msg(self, level: str, message: str):
        filt = self.log_filter.currentText()
        if filt != "All" and filt != level:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] [{level:<7}] {message}"
        self._log_queue.append(line)

    @pyqtSlot()
    def _on_complete(self):
        if not self.btn_stop.isEnabled(): return
        self._restore_controls()
        self._detail_timer.stop()
        
        self.lbl_status_badge.setText("TASK COMPLETE")
        self.lbl_status_badge.setStyleSheet("background-color: #1e3a8a; color: #60a5fa; padding: 8px 20px; border-radius: 4px; font-weight: 900; border: 1px solid #2563eb; letter-spacing: 2px;")

        s      = self.engine.stats
        elapsed = time.time() - self._start_time
        mins, secs = int(elapsed // 60), int(elapsed % 60)

        msg = (f"✅ Complete!\n\n"
               f"Total  : {s.total:,}\n"
               f"Valid  : {s.valid:,}\n"
               f"Found  : {s.found:,}\n"
               f"Invalid: {s.invalid:,}\n"
               f"Errors : {s.errors:,}\n\n"
               f"Time   : {mins}m {secs}s\n"
               f"CPM    : {s.cpm:.0f}\n\n"
               f"Results saved to: {self.out_dir_edit.text()}")

        self._log(LogLevel.SUCCESS, msg.replace("\n", " | "))
        self.statusBar().showMessage(
            f"✅  Done — Valid: {s.valid:,}  Found: {s.found:,}  "
            f"Time: {mins}m {secs}s")
        QMessageBox.information(self, "Complete", msg)

    @pyqtSlot(str, object)
    def _on_server_found(self, domain: str, servers: list):
        for srv in servers:
            r = self.tbl_discovered.rowCount()
            self.tbl_discovered.setRowCount(r + 1)
            self.tbl_discovered.setItem(r, 0, QTableWidgetItem(domain))
            self.tbl_discovered.setItem(r, 1, QTableWidgetItem(srv.host))
            self.tbl_discovered.setItem(r, 2, QTableWidgetItem(str(srv.port)))
            self.tbl_discovered.setItem(r, 3, QTableWidgetItem(srv.protocol.name))

    def _refresh_detail_stats(self):
        if not self._start_time:
            return
        elapsed = time.time() - self._start_time
        mins, secs = int(elapsed // 60), int(elapsed % 60)
        s = self.engine.stats
        checked = max(s.checked, 1)

        self._slabels["elapsed"].setText(f"{mins}m {secs}s")
        self._slabels["cpm"].setText(f"{s.cpm:.1f}")

        if s.cpm > 0:
            rem = (s.total - s.checked) / s.cpm
            self._slabels["eta"].setText(f"{rem:.1f} min")
        else:
            self._slabels["eta"].setText("—")

        self._slabels["valid_rate"].setText(f"{s.valid / checked * 100:.2f}%")
        self._slabels["found_rate"].setText(f"{s.found / checked * 100:.2f}%")
        self._slabels["error_rate"].setText(f"{s.errors / checked * 100:.2f}%")
        self._slabels["cached"].setText(str(len(self.engine.get_cached_servers())))
        self._slabels["threads"].setText(str(self.spin_threads.value()))

    def _log(self, level: LogLevel, msg: str):
        self._on_log_msg(level.value, msg)

    def _filter_results(self, text: str):
        for row in range(self.tbl_results.rowCount()):
            item = self.tbl_results.item(row, 0)
            if not item:
                continue
            cell = item.text()
            show = (text == "All"
                    or (text == "Valid"   and "Valid"   in cell)
                    or (text == "Found"   and "Found"   in cell)
                    or (text == "Invalid" and "Invalid" in cell)
                    or (text == "Errors"  and "Error"   in cell))
            self.tbl_results.setRowHidden(row, not show)

    def _clear_results(self):
        self.tbl_results.setRowCount(0)
        self._result_count = 0
        self.lbl_result_count.setText("0 results")

    def _clear_logs(self):
        self.log_view.clear()

    def _export_results(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Results", "results_export.txt",
            "Text Files (*.txt);;CSV (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                for row in range(self.tbl_results.rowCount()):
                    cols = [
                        (self.tbl_results.item(row, c) or
                         QTableWidgetItem("")).text()
                        for c in range(self.tbl_results.columnCount() - 1)
                    ]
                    fh.write(" | ".join(cols) + "\n")
            self._log(LogLevel.SUCCESS, f"Exported results → {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Export failed:\n{exc}")

    def _export_logs(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Logs", "logs_export.txt", "Text Files (*.txt)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.log_view.toPlainText())
            self._log(LogLevel.SUCCESS, f"Exported logs → {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Export failed:\n{exc}")

    def _open_results_folder(self):
        d = self.out_dir_edit.text().strip() or "results"
        os.makedirs(d, exist_ok=True)
        import subprocess
        try:
            if sys.platform == "win32":
                os.startfile(d)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", d])
            else:
                subprocess.Popen(["xdg-open", d])
        except Exception as exc:
            self._log(LogLevel.ERROR, f"Cannot open folder: {exc}")

    def closeEvent(self, event):
        if self.engine.is_running:
            if QMessageBox.question(
                    self, "Exit?",
                    "Checker is still running. Exit anyway?",
                    QMessageBox.StandardButton.Yes |
                    QMessageBox.StandardButton.No
            ) == QMessageBox.StandardButton.No:
                event.ignore()
                return
            self.engine.stop()
        event.accept()