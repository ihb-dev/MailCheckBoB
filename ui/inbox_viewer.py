"""Full-featured inbox reader window."""

import email
import email.header
import imaplib
import poplib
import ssl
import socket
import threading
from email.message import Message
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QSplitter, QListWidget,
    QListWidgetItem, QLabel, QPushButton, QTextBrowser, QLineEdit,
    QMessageBox, QComboBox, QProgressBar, QFrame, QApplication,
    QWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QGuiApplication, QFont

from core.models          import Protocol
from core.providers       import get_servers_for_domain
from core.server_detector import detect_servers
from ui.resources         import Icons


def _decode_header(raw) -> str:
    if raw is None:
        return ""
    try:
        parts = email.header.decode_header(raw)
        out = []
        for text, enc in parts:
            if isinstance(text, bytes):
                try:
                    out.append(text.decode(enc or "utf-8", errors="replace"))
                except LookupError:
                    out.append(text.decode("utf-8", errors="replace"))
            else:
                out.append(text)
        return "".join(out).strip()
    except Exception:
        return str(raw)


def _get_body(msg: Message) -> tuple[str, str]:
    plain, html = "", ""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp  = str(part.get("Content-Disposition") or "")
            if "attachment" in disp.lower():
                continue
            try:
                payload = part.get_payload(decode=True)
                if payload is None:
                    continue
                charset = part.get_content_charset() or "utf-8"
                text = payload.decode(charset, errors="replace")
                if ctype == "text/plain" and not plain:
                    plain = text
                elif ctype == "text/html" and not html:
                    html = text
            except Exception:
                continue
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload is not None:
                charset = msg.get_content_charset() or "utf-8"
                text = payload.decode(charset, errors="replace")
                if msg.get_content_type() == "text/html":
                    html = text
                else:
                    plain = text
        except Exception:
            pass
    return plain, html


class MailFetcher(QThread):
    sig_status   = pyqtSignal(str)
    sig_folders  = pyqtSignal(list)
    sig_messages = pyqtSignal(list)
    sig_body     = pyqtSignal(str, str, str, dict)
    sig_error    = pyqtSignal(str)
    sig_finished = pyqtSignal()

    MODE_FOLDERS  = "folders"
    MODE_MESSAGES = "messages"
    MODE_BODY     = "body"

    def __init__(self, email_addr: str, password: str, timeout: float = 20.0):
        super().__init__()
        self.email    = email_addr
        self.password = password
        self.timeout  = timeout

        self._mode   = self.MODE_MESSAGES
        self._folder = "INBOX"
        self._uid    = ""
        self._limit  = 50

        self._imap: Optional[imaplib.IMAP4_SSL] = None
        self._pop3: Optional[poplib.POP3_SSL]   = None
        self._proto: Optional[Protocol]         = None
        self._server_used = ""

        self._lock = threading.Lock()

    def request_folders(self):
        self._mode = self.MODE_FOLDERS
        self.start()

    def request_messages(self, folder: str = "INBOX", limit: int = 50):
        self._mode   = self.MODE_MESSAGES
        self._folder = folder
        self._limit  = limit
        self.start()

    def request_body(self, uid: str, folder: str = "INBOX"):
        self._mode   = self.MODE_BODY
        self._uid    = uid
        self._folder = folder
        self.start()

    def close(self):
        try:
            if self._imap:
                self._imap.logout()
        except Exception:
            pass
        try:
            if self._pop3:
                self._pop3.quit()
        except Exception:
            pass
        self._imap = None
        self._pop3 = None

    def run(self):
        try:
            if self._imap is None and self._pop3 is None:
                self.sig_status.emit("Connecting…")
                self._connect()

            if self._proto in (Protocol.IMAP_SSL, Protocol.IMAP):
                if self._mode == self.MODE_FOLDERS:
                    self._imap_list_folders()
                elif self._mode == self.MODE_MESSAGES:
                    self._imap_fetch_messages()
                elif self._mode == self.MODE_BODY:
                    self._imap_fetch_body()
            else:
                if self._mode == self.MODE_FOLDERS:
                    self.sig_folders.emit(["INBOX"])
                elif self._mode == self.MODE_MESSAGES:
                    self._pop3_fetch_messages()
                elif self._mode == self.MODE_BODY:
                    self._pop3_fetch_body()

        except Exception as exc:
            self.sig_error.emit(f"{type(exc).__name__}: {exc}")
        finally:
            self.sig_finished.emit()

    def _connect(self):
        domain  = self.email.split("@")[1].lower()
        servers = get_servers_for_domain(domain) or detect_servers(domain)
        if not servers:
            raise RuntimeError(f"No servers found for {domain}")

        last_exc = None
        for srv in sorted(servers, key=lambda s: s.priority):
            try:
                self.sig_status.emit(
                    f"Trying {srv.host}:{srv.port} ({srv.protocol.name})…")

                if srv.protocol == Protocol.IMAP_SSL:
                    ctx = ssl.create_default_context()
                    ctx.check_hostname = False
                    ctx.verify_mode = ssl.CERT_NONE
                    self._imap = imaplib.IMAP4_SSL(srv.host, srv.port,
                                                    ssl_context=ctx,
                                                    timeout=self.timeout)
                    self._imap.login(self.email, self.password)

                elif srv.protocol == Protocol.IMAP:
                    self._imap = imaplib.IMAP4(srv.host, srv.port,
                                                timeout=self.timeout)
                    self._imap.login(self.email, self.password)

                elif srv.protocol == Protocol.POP3_SSL:
                    ctx = ssl.create_default_context()
                    ctx.check_hostname = False
                    ctx.verify_mode = ssl.CERT_NONE
                    self._pop3 = poplib.POP3_SSL(srv.host, srv.port,
                                                  context=ctx,
                                                  timeout=self.timeout)
                    self._pop3.user(self.email)
                    self._pop3.pass_(self.password)

                elif srv.protocol == Protocol.POP3:
                    self._pop3 = poplib.POP3(srv.host, srv.port,
                                              timeout=self.timeout)
                    self._pop3.user(self.email)
                    self._pop3.pass_(self.password)

                self._proto        = srv.protocol
                self._server_used  = f"{srv.host}:{srv.port}"
                self.sig_status.emit(
                    f"Connected: {self._server_used} ({self._proto.name})")
                return

            except Exception as exc:
                last_exc = exc
                try:
                    if self._imap:  self._imap.shutdown()
                except Exception:
                    pass
                try:
                    if self._pop3:  self._pop3.close()
                except Exception:
                    pass
                self._imap = None
                self._pop3 = None
                continue

        raise RuntimeError(f"All servers failed. Last error: {last_exc}")

    def _imap_list_folders(self):
        typ, data = self._imap.list()
        folders = []
        if typ == "OK":
            for line in data:
                if not line:
                    continue
                try:
                    text = line.decode(errors="replace") \
                        if isinstance(line, bytes) else line
                    if '"' in text:
                        name = text.rsplit('"', 2)[-2]
                    else:
                        name = text.split()[-1]
                    folders.append(name)
                except Exception:
                    continue
        if "INBOX" not in folders:
            folders.insert(0, "INBOX")
        self.sig_folders.emit(folders)

    def _imap_fetch_messages(self):
        try:
            self._imap.select(self._folder, readonly=True)
        except Exception:
            self._imap.select("INBOX", readonly=True)

        typ, data = self._imap.search(None, "ALL")
        if typ != "OK" or not data or not data[0]:
            self.sig_messages.emit([])
            return

        ids = data[0].split()
        ids = ids[-self._limit:]
        ids.reverse()

        results = []
        for idx, mid in enumerate(ids, 1):
            self.sig_status.emit(f"Loading {idx}/{len(ids)}…")
            try:
                typ, mdata = self._imap.fetch(
                    mid, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
                if typ != "OK":
                    continue
                for part in mdata:
                    if isinstance(part, tuple):
                        header_bytes = part[1]
                        msg = email.message_from_bytes(header_bytes)
                        results.append((
                            mid.decode() if isinstance(mid, bytes) else str(mid),
                            _decode_header(msg.get("From", "")),
                            _decode_header(msg.get("Subject", "(no subject)")),
                            _decode_header(msg.get("Date", "")),
                        ))
                        break
            except Exception:
                continue

        self.sig_messages.emit(results)

    def _imap_fetch_body(self):
        try:
            self._imap.select(self._folder, readonly=True)
        except Exception:
            self._imap.select("INBOX", readonly=True)

        try:
            typ, data = self._imap.fetch(self._uid.encode(), "(RFC822)")
        except Exception:
            typ, data = self._imap.fetch(self._uid, "(RFC822)")

        if typ != "OK" or not data:
            self.sig_error.emit("Could not fetch message body.")
            return

        raw = None
        for part in data:
            if isinstance(part, tuple):
                raw = part[1]
                break
        if not raw:
            self.sig_error.emit("Empty message body.")
            return

        msg = email.message_from_bytes(raw)
        plain, html = _get_body(msg)

        headers = {
            "From":    _decode_header(msg.get("From", "")),
            "To":      _decode_header(msg.get("To", "")),
            "Subject": _decode_header(msg.get("Subject", "(no subject)")),
            "Date":    _decode_header(msg.get("Date", "")),
        }
        self.sig_body.emit(self._uid, plain, html, headers)

    def _pop3_fetch_messages(self):
        total = len(self._pop3.list()[1])
        limit = min(total, self._limit)
        results = []
        for i in range(total, max(total - limit, 0), -1):
            self.sig_status.emit(f"Loading {total - i + 1}/{limit}…")
            try:
                _, lines, _ = self._pop3.top(i, 0)
                header_text = b"\r\n".join(lines)
                msg = email.message_from_bytes(header_text)
                results.append((
                    str(i),
                    _decode_header(msg.get("From", "")),
                    _decode_header(msg.get("Subject", "(no subject)")),
                    _decode_header(msg.get("Date", "")),
                ))
            except Exception:
                continue
        self.sig_messages.emit(results)

    def _pop3_fetch_body(self):
        try:
            resp, lines, octets = self._pop3.retr(int(self._uid))
            raw = b"\r\n".join(lines)
            msg = email.message_from_bytes(raw)
            plain, html = _get_body(msg)
            headers = {
                "From":    _decode_header(msg.get("From", "")),
                "To":      _decode_header(msg.get("To", "")),
                "Subject": _decode_header(msg.get("Subject", "(no subject)")),
                "Date":    _decode_header(msg.get("Date", "")),
            }
            self.sig_body.emit(self._uid, plain, html, headers)
        except Exception as exc:
            self.sig_error.emit(f"POP3 body error: {exc}")


class InboxViewer(QDialog):
    def __init__(self, email_addr: str, password: str, parent=None):
        super().__init__(parent)
        self.email    = email_addr
        self.password = password

        self.setWindowTitle(f"{Icons.MAIL}  Inbox — {email_addr}")
        self.setMinimumSize(1100, 700)
        self.resize(1250, 800)

        self._current_folder = "INBOX"
        self._messages       = []

        self._last_plain = ""
        self._last_html  = ""

        self._build_ui()

        self.fetcher = MailFetcher(email_addr, password)
        self.fetcher.sig_status.connect(self._on_status)
        self.fetcher.sig_folders.connect(self._on_folders)
        self.fetcher.sig_messages.connect(self._on_messages)
        self.fetcher.sig_body.connect(self._on_body)
        self.fetcher.sig_error.connect(self._on_error)
        self.fetcher.sig_finished.connect(self._on_finished)

        self._set_busy(True)
        self.fetcher.request_folders()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 8px;
            }
            QFrame QLabel { border: none; background: transparent; }
        """)
        header.setFixedHeight(64)
        hh = QHBoxLayout(header)
        hh.setContentsMargins(14, 8, 14, 8)
        hh.setSpacing(8)

        info = QVBoxLayout()
        info.setSpacing(2)
        t = QLabel(f"{Icons.MAIL}  {self.email}")
        t.setStyleSheet("font-size: 15px; font-weight: bold; color: #58a6ff;")
        s = QLabel("Connecting…")
        s.setStyleSheet("font-size: 11px; color: #8b949e;")
        info.addWidget(t)
        info.addWidget(s)
        hh.addLayout(info)
        hh.addStretch()

        self.lbl_status = s

        hh.addWidget(QLabel("Load:"))
        self.cmb_limit = QComboBox()
        self.cmb_limit.addItems(["25", "50", "100", "200", "500"])
        self.cmb_limit.setCurrentText("50")
        self.cmb_limit.setFixedWidth(75)
        self.cmb_limit.setFixedHeight(32)
        hh.addWidget(self.cmb_limit)

        self.btn_refresh = QPushButton(f"{Icons.REFRESH}  Refresh")
        self.btn_refresh.setFixedSize(120, 32)
        self.btn_refresh.clicked.connect(self._refresh)
        hh.addWidget(self.btn_refresh)

        root.addWidget(header)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setFixedHeight(4)
        self.progress.setTextVisible(False)
        self.progress.hide()
        root.addWidget(self.progress)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        # Folders (left)
        folders_wrap = QWidget()
        fwv = QVBoxLayout(folders_wrap)
        fwv.setContentsMargins(0, 0, 0, 0)
        fwv.setSpacing(4)
        lbl_f = QLabel(f"{Icons.FOLDER}  FOLDERS")
        lbl_f.setStyleSheet(
            "color: #8b949e; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        fwv.addWidget(lbl_f)
        self.list_folders = QListWidget()
        self.list_folders.itemClicked.connect(self._on_folder_click)
        fwv.addWidget(self.list_folders, 1)
        splitter.addWidget(folders_wrap)

        # Messages (middle)
        msg_wrap = QWidget()
        mwv = QVBoxLayout(msg_wrap)
        mwv.setContentsMargins(0, 0, 0, 0)
        mwv.setSpacing(4)

        top = QHBoxLayout()
        lbl_m = QLabel(f"{Icons.MAIL}  MESSAGES")
        lbl_m.setStyleSheet(
            "color: #8b949e; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        top.addWidget(lbl_m)
        top.addStretch()
        self.lbl_msg_count = QLabel("0 msgs")
        self.lbl_msg_count.setStyleSheet("color: #8b949e; font-size: 11px;")
        top.addWidget(self.lbl_msg_count)
        mwv.addLayout(top)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍  Filter by sender or subject…")
        self.search_edit.setFixedHeight(30)
        self.search_edit.textChanged.connect(self._filter_messages)
        mwv.addWidget(self.search_edit)

        self.list_messages = QListWidget()
        self.list_messages.itemClicked.connect(self._on_message_click)
        mwv.addWidget(self.list_messages, 1)
        splitter.addWidget(msg_wrap)

        # Preview (right)
        prev_wrap = QWidget()
        pwv = QVBoxLayout(prev_wrap)
        pwv.setContentsMargins(0, 0, 0, 0)
        pwv.setSpacing(4)

        head = QHBoxLayout()
        lbl_p = QLabel(f"{Icons.FILE}  PREVIEW")
        lbl_p.setStyleSheet(
            "color: #8b949e; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        head.addWidget(lbl_p)
        head.addStretch()

        self.btn_toggle = QPushButton("HTML")
        self.btn_toggle.setCheckable(True)
        self.btn_toggle.setChecked(True)
        self.btn_toggle.setFixedSize(70, 26)
        self.btn_toggle.clicked.connect(self._toggle_view)
        head.addWidget(self.btn_toggle)

        self.btn_copy_body = QPushButton(f"{Icons.SAVE}")
        self.btn_copy_body.setFixedSize(34, 26)
        self.btn_copy_body.setToolTip("Copy body to clipboard")
        self.btn_copy_body.clicked.connect(self._copy_body)
        head.addWidget(self.btn_copy_body)

        pwv.addLayout(head)

        self.headers_view = QTextBrowser()
        self.headers_view.setFixedHeight(100)
        self.headers_view.setStyleSheet("""
            QTextBrowser {
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Consolas', monospace;
                font-size: 11px;
            }
        """)
        pwv.addWidget(self.headers_view)

        self.body_view = QTextBrowser()
        self.body_view.setOpenExternalLinks(True)
        self.body_view.setStyleSheet("""
            QTextBrowser {
                background-color: #0d1117;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        pwv.addWidget(self.body_view, 1)

        splitter.addWidget(prev_wrap)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 4)
        splitter.setSizes([200, 420, 580])

        root.addWidget(splitter, 1)

    def _set_busy(self, busy: bool):
        if busy:
            self.progress.show()
            self.btn_refresh.setEnabled(False)
        else:
            self.progress.hide()
            self.btn_refresh.setEnabled(True)

    def _refresh(self):
        limit = int(self.cmb_limit.currentText())
        self._set_busy(True)
        self.fetcher.request_messages(self._current_folder, limit)

    def _on_folder_click(self, item: QListWidgetItem):
        self._current_folder = item.text()
        self.lbl_status.setText(f"Folder: {self._current_folder}")
        self._refresh()

    def _on_message_click(self, item: QListWidgetItem):
        uid = item.data(Qt.ItemDataRole.UserRole)
        if not uid:
            return
        self.body_view.setPlainText("Loading…")
        self.headers_view.clear()
        self._set_busy(True)
        self.fetcher.request_body(uid, self._current_folder)

    def _toggle_view(self):
        if self.btn_toggle.isChecked():
            self.btn_toggle.setText("HTML")
            if self._last_html:
                self.body_view.setHtml(self._last_html)
            else:
                self.body_view.setPlainText(self._last_plain or "(empty)")
        else:
            self.btn_toggle.setText("TEXT")
            self.body_view.setPlainText(self._last_plain or "(empty)")

    def _copy_body(self):
        text = self.body_view.toPlainText()
        if text:
            QGuiApplication.clipboard().setText(text)
            self.lbl_status.setText("✅ Body copied to clipboard")

    def _filter_messages(self, text: str):
        text = text.lower().strip()
        for i in range(self.list_messages.count()):
            item = self.list_messages.item(i)
            item.setHidden(text not in item.text().lower())

    @pyqtSlot(str)
    def _on_status(self, s: str):
        self.lbl_status.setText(s)

    @pyqtSlot(list)
    def _on_folders(self, folders: list):
        self.list_folders.clear()
        for f in folders:
            self.list_folders.addItem(QListWidgetItem(f))
        for i in range(self.list_folders.count()):
            if self.list_folders.item(i).text().upper() == "INBOX":
                self.list_folders.setCurrentRow(i)
                break
        self._refresh()

    @pyqtSlot(list)
    def _on_messages(self, msgs: list):
        self._messages = msgs
        self.list_messages.clear()
        for uid, frm, subj, date in msgs:
            display = f"{frm or '(unknown)'}\n{subj}\n{date}"
            item = QListWidgetItem(display)
            item.setData(Qt.ItemDataRole.UserRole, uid)
            item.setFont(QFont("Segoe UI", 10))
            self.list_messages.addItem(item)
        self.lbl_msg_count.setText(f"{len(msgs)} msgs")

    @pyqtSlot(str, str, str, dict)
    def _on_body(self, uid: str, plain: str, html: str, headers: dict):
        self._last_plain = plain
        self._last_html  = html

        h = (
            f"<div style='color:#8b949e;'>"
            f"<b style='color:#58a6ff;'>From:</b> {headers.get('From','')}<br>"
            f"<b style='color:#58a6ff;'>To:</b> {headers.get('To','')}<br>"
            f"<b style='color:#58a6ff;'>Date:</b> {headers.get('Date','')}<br>"
            f"<b style='color:#58a6ff;'>Subject:</b> "
            f"<span style='color:#c9d1d9;'>{headers.get('Subject','')}</span>"
            f"</div>"
        )
        self.headers_view.setHtml(h)

        if self.btn_toggle.isChecked() and html:
            self.body_view.setHtml(html)
        else:
            self.body_view.setPlainText(plain or "(empty)")

    @pyqtSlot(str)
    def _on_error(self, msg: str):
        self.lbl_status.setText(f"❌ {msg}")
        QMessageBox.warning(self, "Error", msg)

    @pyqtSlot()
    def _on_finished(self):
        self._set_busy(False)

    def closeEvent(self, event):
        try:
            self.fetcher.close()
            self.fetcher.quit()
            self.fetcher.wait(2000)
        except Exception:
            pass
        event.accept()