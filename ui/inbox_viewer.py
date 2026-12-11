"""Full-featured Unlimited MailViewer (Inbox Reader & Extractor) widget and dialog."""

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
    QWidget, QFileDialog,
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QGuiApplication, QFont

from core.models          import Protocol
from core.providers       import get_servers_for_domain
from core.server_detector import detect_servers
from ui.resources         import Icons
from ui.styles            import ULTRA_STYLESHEET, apply_dark_palette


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


def _quote_imap_folder(folder: str) -> str:
    folder = folder.strip()
    if not folder:
        return "INBOX"
    if (" " in folder or "/" in folder or "&" in folder) and not (
        folder.startswith('"') and folder.endswith('"')
    ):
        escaped = folder.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return folder


class MailFetcher(QThread):
    sig_status         = pyqtSignal(str)
    sig_folders        = pyqtSignal(list)
    sig_messages_start = pyqtSignal(int)
    sig_messages_batch = pyqtSignal(list)
    sig_messages       = pyqtSignal(list)
    sig_progress       = pyqtSignal(int, int)
    sig_body           = pyqtSignal(str, str, str, dict)
    sig_error          = pyqtSignal(str)
    sig_finished       = pyqtSignal()

    MODE_FOLDERS      = "folders"
    MODE_MESSAGES     = "messages"
    MODE_ALL_FOLDERS  = "all_folders"
    MODE_BODY         = "body"

    def __init__(self, email_addr: str = "", password: str = "", timeout: float = 20.0):
        super().__init__()
        self.email    = email_addr.strip()
        self.password = password.strip()
        self.timeout  = timeout

        self._mode   = self.MODE_MESSAGES
        self._folder = "INBOX"
        self._uid    = ""
        self._limit  = 0  # 0 = Unlimited (extract all emails without limits)
        self._stop_requested = False

        self._imap: Optional[imaplib.IMAP4_SSL] = None
        self._pop3: Optional[poplib.POP3_SSL]   = None
        self._proto: Optional[Protocol]         = None
        self._server_used = ""

        self._lock = threading.Lock()

    def set_credentials(self, email_addr: str, password: str):
        new_email = email_addr.strip()
        new_pass  = password.strip()
        if new_email != self.email or new_pass != self.password:
            self.close()
            self.email    = new_email
            self.password = new_pass
            self._proto   = None
            self._server_used = ""

    def stop_fetching(self):
        self._stop_requested = True

    def _WaitIfRunning(self):
        if self.isRunning():
            self._stop_requested = True
            self.wait(2500)
        self._stop_requested = False

    def request_folders(self):
        self._WaitIfRunning()
        self._mode = self.MODE_FOLDERS
        self.start()

    def request_messages(self, folder: str = "INBOX", limit: int = 0):
        """Fetch messages in folder. limit <= 0 means ALL messages without limit."""
        self._WaitIfRunning()
        self._mode   = self.MODE_MESSAGES
        self._folder = folder
        self._limit  = limit
        self.start()

    def request_all_folders_messages(self, limit_per_folder: int = 0):
        """Extract all emails across all folders without limits."""
        self._WaitIfRunning()
        self._mode  = self.MODE_ALL_FOLDERS
        self._limit = limit_per_folder
        self.start()

    def request_body(self, uid: str, folder: str = "INBOX"):
        self._WaitIfRunning()
        self._mode   = self.MODE_BODY
        self._uid    = uid
        self._folder = folder
        self.start()

    def close(self):
        self._stop_requested = True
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
            if not self.email or "@" not in self.email:
                self.sig_error.emit("Please enter a valid email:password account.")
                return

            if self._imap is None and self._pop3 is None:
                self.sig_status.emit(f"Connecting to {self.email}…")
                self._connect()

            if self._proto in (Protocol.IMAP_SSL, Protocol.IMAP):
                if self._mode == self.MODE_FOLDERS:
                    self._imap_list_folders()
                elif self._mode == self.MODE_MESSAGES:
                    self._imap_fetch_messages(self._folder)
                elif self._mode == self.MODE_ALL_FOLDERS:
                    self._imap_fetch_all_folders()
                elif self._mode == self.MODE_BODY:
                    self._imap_fetch_body()
            else:
                if self._mode == self.MODE_FOLDERS:
                    self.sig_folders.emit(["INBOX"])
                elif self._mode in (self.MODE_MESSAGES, self.MODE_ALL_FOLDERS):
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
            if self._stop_requested:
                raise RuntimeError("Connection cancelled")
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

    def _get_imap_folders_list(self) -> list[str]:
        typ, data = self._imap.list()
        folders = []
        if typ == "OK" and data:
            for line in data:
                if not line:
                    continue
                try:
                    text = line.decode(errors="replace") \
                        if isinstance(line, bytes) else str(line)
                    if "\\Noselect" in text or "\\NonExistent" in text:
                        continue
                    if '"' in text:
                        name = text.rsplit('"', 2)[-2]
                    else:
                        name = text.split()[-1]
                    if name and name not in folders:
                        folders.append(name)
                except Exception:
                    continue
        if "INBOX" not in folders:
            folders.insert(0, "INBOX")
        return folders

    def _imap_list_folders(self):
        folders = self._get_imap_folders_list()
        self.sig_folders.emit(folders)

    def _select_imap_folder(self, folder: str) -> bool:
        for candidate in (_quote_imap_folder(folder), folder, "INBOX"):
            try:
                typ, _ = self._imap.select(candidate, readonly=True)
                if typ == "OK":
                    return True
            except Exception:
                continue
        return False

    def _fetch_imap_chunk_headers(self, chunk_ids: list[bytes], folder: str) -> list[tuple]:
        """Fetch a batch of message headers in a single IMAP round-trip with fallback."""
        batch_results = []
        msg_set = b",".join(chunk_ids)
        try:
            typ, mdata = self._imap.fetch(
                msg_set, "(BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE)])"
            )
            if typ == "OK" and mdata:
                parsed_map = {}
                for part in mdata:
                    if isinstance(part, tuple) and len(part) >= 2 and isinstance(part[1], (bytes, bytearray)):
                        meta = part[0].decode(errors="replace") if isinstance(part[0], bytes) else str(part[0])
                        seq_id = meta.split()[0] if meta.split() else ""
                        msg = email.message_from_bytes(part[1])
                        parsed_map[seq_id] = (
                            f"{folder}::{seq_id}" if self._mode == self.MODE_ALL_FOLDERS else seq_id,
                            _decode_header(msg.get("From", "")),
                            _decode_header(msg.get("Subject", "(no subject)")),
                            _decode_header(msg.get("Date", "")),
                        )
                if parsed_map:
                    for mid in chunk_ids:
                        s_mid = mid.decode(errors="replace") if isinstance(mid, bytes) else str(mid)
                        if s_mid in parsed_map:
                            batch_results.append(parsed_map[s_mid])
                    if batch_results:
                        return batch_results
        except Exception:
            pass

        # Fallback: one-by-one if server didn't return batch tuples cleanly
        for mid in chunk_ids:
            if self._stop_requested:
                break
            try:
                typ, mdata = self._imap.fetch(
                    mid, "(BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE)])"
                )
                if typ != "OK" or not mdata:
                    continue
                for part in mdata:
                    if isinstance(part, tuple) and len(part) >= 2:
                        header_bytes = part[1]
                        msg = email.message_from_bytes(header_bytes)
                        s_mid = mid.decode(errors="replace") if isinstance(mid, bytes) else str(mid)
                        batch_results.append((
                            f"{folder}::{s_mid}" if self._mode == self.MODE_ALL_FOLDERS else s_mid,
                            _decode_header(msg.get("From", "")),
                            _decode_header(msg.get("Subject", "(no subject)")),
                            _decode_header(msg.get("Date", "")),
                        ))
                        break
            except Exception:
                continue
        return batch_results

    def _imap_fetch_messages(self, folder: str = "INBOX"):
        if not self._select_imap_folder(folder):
            self.sig_messages_start.emit(0)
            self.sig_messages.emit([])
            return

        typ, data = self._imap.search(None, "ALL")
        if typ != "OK" or not data or not data[0]:
            self.sig_messages_start.emit(0)
            self.sig_messages.emit([])
            self.sig_status.emit(f"Folder '{folder}' is empty (0 messages).")
            return

        ids = data[0].split()
        # If self._limit > 0, take latest N; if self._limit <= 0, extract ALL without limits!
        if self._limit and self._limit > 0:
            ids = ids[-self._limit:]
        ids.reverse()  # newest first

        total = len(ids)
        self.sig_messages_start.emit(total)
        self.sig_progress.emit(0, total)

        results = []
        batch_size = 100
        for start_idx in range(0, total, batch_size):
            if self._stop_requested:
                self.sig_status.emit(f"Stopped at {len(results):,}/{total:,} messages.")
                break
            chunk = ids[start_idx:start_idx + batch_size]
            done_count = min(start_idx + len(chunk), total)
            self.sig_status.emit(
                f"Extracting [{folder}] {done_count:,} / {total:,} emails (Unlimited)…"
            )
            batch = self._fetch_imap_chunk_headers(chunk, folder)
            if batch:
                results.extend(batch)
                self.sig_messages_batch.emit(batch)
            self.sig_progress.emit(done_count, total)

        self.sig_status.emit(
            f"✅ Extracted {len(results):,} emails from {folder} ({self._server_used})"
        )
        self.sig_messages.emit(results)

    def _imap_fetch_all_folders(self):
        folders = self._get_imap_folders_list()
        all_results = []
        self.sig_messages_start.emit(0)

        for folder in folders:
            if self._stop_requested:
                break
            if not self._select_imap_folder(folder):
                continue
            try:
                typ, data = self._imap.search(None, "ALL")
                if typ != "OK" or not data or not data[0]:
                    continue
                ids = data[0].split()
                if self._limit and self._limit > 0:
                    ids = ids[-self._limit:]
                ids.reverse()

                total_f = len(ids)
                batch_size = 100
                for start_idx in range(0, total_f, batch_size):
                    if self._stop_requested:
                        break
                    chunk = ids[start_idx:start_idx + batch_size]
                    done_f = min(start_idx + len(chunk), total_f)
                    self.sig_status.emit(
                        f"Extracting [{folder}] {done_f:,}/{total_f:,} (Total: {len(all_results):,})…"
                    )
                    batch = self._fetch_imap_chunk_headers(chunk, folder)
                    if batch:
                        # Tag subject with folder name so user knows where it came from
                        tagged_batch = [
                            (uid, frm, f"[{folder}] {subj}", dt)
                            for uid, frm, subj, dt in batch
                        ]
                        all_results.extend(tagged_batch)
                        self.sig_messages_batch.emit(tagged_batch)
                    self.sig_progress.emit(done_f, total_f)
            except Exception:
                continue

        self.sig_status.emit(
            f"✅ Extracted {len(all_results):,} total emails across {len(folders)} folders!"
        )
        self.sig_messages.emit(all_results)

    def _imap_fetch_body(self):
        target_folder = self._folder
        target_uid    = self._uid
        if "::" in target_uid:
            target_folder, target_uid = target_uid.split("::", 1)

        self._select_imap_folder(target_folder)

        try:
            typ, data = self._imap.fetch(target_uid.encode(), "(RFC822)")
        except Exception:
            typ, data = self._imap.fetch(target_uid, "(RFC822)")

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
            "Folder":  target_folder,
        }
        self.sig_body.emit(self._uid, plain, html, headers)

    def _pop3_fetch_messages(self):
        total = len(self._pop3.list()[1])
        # If self._limit <= 0, extract ALL messages without limit!
        limit = total if (not self._limit or self._limit <= 0) else min(total, self._limit)
        self.sig_messages_start.emit(limit)
        self.sig_progress.emit(0, max(limit, 1))

        results = []
        batch = []
        for idx, i in enumerate(range(total, max(total - limit, 0), -1), 1):
            if self._stop_requested:
                break
            self.sig_status.emit(f"Extracting POP3 {idx:,} / {limit:,} emails…")
            try:
                _, lines, _ = self._pop3.top(i, 0)
                header_text = b"\r\n".join(lines)
                msg = email.message_from_bytes(header_text)
                item = (
                    str(i),
                    _decode_header(msg.get("From", "")),
                    _decode_header(msg.get("Subject", "(no subject)")),
                    _decode_header(msg.get("Date", "")),
                )
                results.append(item)
                batch.append(item)
                if len(batch) >= 25:
                    self.sig_messages_batch.emit(batch)
                    batch = []
                self.sig_progress.emit(idx, limit)
            except Exception:
                continue

        if batch:
            self.sig_messages_batch.emit(batch)

        self.sig_status.emit(
            f"✅ Extracted {len(results):,} emails ({self._server_used})"
        )
        self.sig_messages.emit(results)

    def _pop3_fetch_body(self):
        try:
            uid_num = self._uid.split("::")[-1]
            resp, lines, octets = self._pop3.retr(int(uid_num))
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


class MailViewerWidget(QWidget):
    """Reusable full-featured MailViewer widget supporting direct mail:pass input and unlimited extraction."""

    def __init__(self, email_addr: str = "", password: str = "", parent=None):
        super().__init__(parent)
        self.email    = email_addr.strip()
        self.password = password.strip()

        self._current_folder = "INBOX"
        self._messages       = []

        self._last_plain = ""
        self._last_html  = ""

        self._build_ui()

        self.fetcher = MailFetcher(self.email, self.password)
        self.fetcher.sig_status.connect(self._on_status)
        self.fetcher.sig_folders.connect(self._on_folders)
        self.fetcher.sig_messages_start.connect(self._on_messages_start)
        self.fetcher.sig_messages_batch.connect(self._on_messages_batch)
        self.fetcher.sig_messages.connect(self._on_messages_done)
        self.fetcher.sig_progress.connect(self._on_progress)
        self.fetcher.sig_body.connect(self._on_body)
        self.fetcher.sig_error.connect(self._on_error)
        self.fetcher.sig_finished.connect(self._on_finished)

        if self.email and self.password:
            self.account_edit.setText(f"{self.email}:{self.password}")
            self._set_busy(True)
            self.fetcher.request_folders()

    def load_account(self, combo_or_email: str, password: str = ""):
        """Load an account from 'mail:pass' or (email, password) and extract all emails."""
        if password:
            email_addr = combo_or_email.strip()
            pw = password.strip()
        else:
            raw = combo_or_email.strip()
            if ":" not in raw or "@" not in raw:
                QMessageBox.warning(
                    self, "Invalid Format",
                    "Please enter the account in mail:pass format (e.g. user@example.com:pass123)."
                )
                return
            email_addr, pw = raw.split(":", 1)
            email_addr = email_addr.strip()
            pw = pw.strip()

        if not email_addr or not pw or "@" not in email_addr:
            QMessageBox.warning(
                self, "Invalid Format",
                "Please enter a valid email:password account."
            )
            return

        self.email    = email_addr
        self.password = pw
        self.account_edit.setText(f"{self.email}:{self.password}")
        self.lbl_title.setText(f"{Icons.MAIL}  MAILVIEWER — {self.email}")
        self.list_folders.clear()
        self.list_messages.clear()
        self.headers_view.clear()
        self.body_view.clear()
        self._messages.clear()
        self.lbl_msg_count.setText("0 msgs")

        self.fetcher.set_credentials(self.email, self.password)
        self._set_busy(True)
        self.fetcher.request_folders()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # Top Direct Account Entry Bar (mail:pass)
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #0d1522;
                border: 1px solid #1e3a5f;
                border-radius: 8px;
            }
            QFrame QLabel { border: none; background: transparent; }
        """)
        hv = QVBoxLayout(header)
        hv.setContentsMargins(14, 10, 14, 10)
        hv.setSpacing(8)

        # Row 1: Direct mail:pass input + Connect & Extract All + All Folders + Export
        input_row = QHBoxLayout()
        input_row.setSpacing(8)

        lbl_mv = QLabel(f"{Icons.MAIL}  MAILVIEWER:")
        lbl_mv.setStyleSheet("font-size: 13px; font-weight: 900; color: #00f2ff; letter-spacing: 1px;")
        input_row.addWidget(lbl_mv)

        self.account_edit = QLineEdit()
        self.account_edit.setPlaceholderText(
            "Enter account directly: mail:pass (e.g. example@domain.com:password) — Extracts ALL emails without limits"
        )
        self.account_edit.setMinimumHeight(34)
        self.account_edit.returnPressed.connect(self._on_connect_clicked)
        input_row.addWidget(self.account_edit, 1)

        self.btn_connect = QPushButton(f"{Icons.ROCKET}  Extract All (mail:pass)")
        self.btn_connect.setObjectName("actionBtn")
        self.btn_connect.setFixedHeight(34)
        self.btn_connect.clicked.connect(self._on_connect_clicked)
        input_row.addWidget(self.btn_connect)

        self.btn_all_folders = QPushButton(f"{Icons.FOLDER}  All Folders")
        self.btn_all_folders.setToolTip("Extract all emails from ALL folders without limits")
        self.btn_all_folders.setFixedHeight(34)
        self.btn_all_folders.clicked.connect(self._extract_all_folders)
        input_row.addWidget(self.btn_all_folders)

        self.btn_stop_fetch = QPushButton(f"{Icons.STOP}  Stop")
        self.btn_stop_fetch.setObjectName("stopBtn")
        self.btn_stop_fetch.setFixedHeight(34)
        self.btn_stop_fetch.setEnabled(False)
        self.btn_stop_fetch.clicked.connect(self._stop_fetch)
        input_row.addWidget(self.btn_stop_fetch)

        hv.addLayout(input_row)

        # Row 2: Account status, Limit selector (Default: ALL Unlimited), Refresh, Export
        status_row = QHBoxLayout()
        status_row.setSpacing(10)

        self.lbl_title = QLabel(
            f"{Icons.MAIL}  {self.email}" if self.email else f"{Icons.MAIL}  No account loaded"
        )
        self.lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #38bdf8;")
        status_row.addWidget(self.lbl_title)

        self.lbl_status = QLabel("Ready — Enter mail:pass above and click Extract All")
        self.lbl_status.setStyleSheet("font-size: 12px; color: #94a3b8;")
        status_row.addWidget(self.lbl_status, 1)

        status_row.addWidget(QLabel("Limit:"))
        self.cmb_limit = QComboBox()
        self.cmb_limit.addItems([
            "ALL (Unlimited)",
            "1000",
            "500",
            "200",
            "100",
            "50",
        ])
        self.cmb_limit.setCurrentIndex(0)  # Default: ALL (Unlimited)
        self.cmb_limit.setFixedWidth(150)
        self.cmb_limit.setFixedHeight(30)
        status_row.addWidget(self.cmb_limit)

        self.btn_refresh = QPushButton(f"{Icons.REFRESH}  Refresh")
        self.btn_refresh.setFixedHeight(30)
        self.btn_refresh.clicked.connect(self._refresh)
        status_row.addWidget(self.btn_refresh)

        self.btn_export = QPushButton(f"{Icons.EXPORT}  Export Emails")
        self.btn_export.setFixedHeight(30)
        self.btn_export.clicked.connect(self._export_all_messages)
        status_row.addWidget(self.btn_export)

        hv.addLayout(status_row)
        root.addWidget(header)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(6)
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
            "color: #7dd3fc; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        fwv.addWidget(lbl_f)
        self.list_folders = QListWidget()
        self.list_folders.setAlternatingRowColors(True)
        self.list_folders.itemClicked.connect(self._on_folder_click)
        fwv.addWidget(self.list_folders, 1)
        splitter.addWidget(folders_wrap)

        # Messages (middle)
        msg_wrap = QWidget()
        mwv = QVBoxLayout(msg_wrap)
        mwv.setContentsMargins(0, 0, 0, 0)
        mwv.setSpacing(4)

        top = QHBoxLayout()
        lbl_m = QLabel(f"{Icons.MAIL}  EXTRACTED EMAILS (UNLIMITED)")
        lbl_m.setStyleSheet(
            "color: #7dd3fc; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        top.addWidget(lbl_m)
        top.addStretch()
        self.lbl_msg_count = QLabel("0 msgs")
        self.lbl_msg_count.setStyleSheet("color: #00f2ff; font-weight: bold; font-size: 12px;")
        top.addWidget(self.lbl_msg_count)
        mwv.addLayout(top)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍  Filter extracted emails by sender, subject, or date…")
        self.search_edit.setFixedHeight(32)
        self.search_edit.textChanged.connect(self._filter_messages)
        mwv.addWidget(self.search_edit)

        self.list_messages = QListWidget()
        self.list_messages.setAlternatingRowColors(True)
        self.list_messages.itemClicked.connect(self._on_message_click)
        mwv.addWidget(self.list_messages, 1)
        splitter.addWidget(msg_wrap)

        # Preview (right)
        prev_wrap = QWidget()
        pwv = QVBoxLayout(prev_wrap)
        pwv.setContentsMargins(0, 0, 0, 0)
        pwv.setSpacing(4)

        head = QHBoxLayout()
        lbl_p = QLabel(f"{Icons.FILE}  MESSAGE PREVIEW")
        lbl_p.setStyleSheet(
            "color: #7dd3fc; font-weight: bold; font-size: 11px; "
            "letter-spacing: 1px; padding: 4px;")
        head.addWidget(lbl_p)
        head.addStretch()

        self.btn_toggle = QPushButton("HTML")
        self.btn_toggle.setCheckable(True)
        self.btn_toggle.setChecked(True)
        self.btn_toggle.setFixedSize(75, 28)
        self.btn_toggle.clicked.connect(self._toggle_view)
        head.addWidget(self.btn_toggle)

        self.btn_copy_body = QPushButton(f"{Icons.SAVE} Copy")
        self.btn_copy_body.setFixedSize(80, 28)
        self.btn_copy_body.setToolTip("Copy message body to clipboard")
        self.btn_copy_body.clicked.connect(self._copy_body)
        head.addWidget(self.btn_copy_body)

        pwv.addLayout(head)

        self.headers_view = QTextBrowser()
        self.headers_view.setFixedHeight(105)
        self.headers_view.setStyleSheet("""
            QTextBrowser {
                background-color: #0d1422;
                border: 1px solid #1e293b;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Consolas', monospace;
                font-size: 11px;
                color: #e2e8f0;
            }
        """)
        pwv.addWidget(self.headers_view)

        self.body_view = QTextBrowser()
        self.body_view.setOpenExternalLinks(True)
        self.body_view.setStyleSheet("""
            QTextBrowser {
                background-color: #0b1019;
                border: 1px solid #1e293b;
                border-radius: 6px;
                padding: 10px;
                color: #e2e8f0;
            }
        """)
        pwv.addWidget(self.body_view, 1)

        splitter.addWidget(prev_wrap)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 4)
        splitter.setSizes([200, 440, 580])

        root.addWidget(splitter, 1)

    def _parse_limit(self) -> int:
        txt = self.cmb_limit.currentText().strip()
        if txt.upper().startswith("ALL") or not txt.isdigit():
            return 0  # Unlimited
        return int(txt)

    def _on_connect_clicked(self):
        raw = self.account_edit.text().strip()
        self.load_account(raw)

    def _stop_fetch(self):
        self.fetcher.stop_fetching()
        self.lbl_status.setText("⏹ Stopping extraction…")

    def _set_busy(self, busy: bool):
        if busy:
            self.progress.show()
            self.btn_refresh.setEnabled(False)
            self.btn_connect.setEnabled(False)
            self.btn_all_folders.setEnabled(False)
            self.btn_stop_fetch.setEnabled(True)
        else:
            self.progress.hide()
            self.btn_refresh.setEnabled(True)
            self.btn_connect.setEnabled(True)
            self.btn_all_folders.setEnabled(True)
            self.btn_stop_fetch.setEnabled(False)

    def _refresh(self):
        if not self.email or not self.password:
            if self.account_edit.text().strip():
                self._on_connect_clicked()
            return
        limit = self._parse_limit()
        self._set_busy(True)
        self.fetcher.request_messages(self._current_folder, limit)

    def _extract_all_folders(self):
        if not self.email or not self.password:
            raw = self.account_edit.text().strip()
            if raw and ":" in raw and "@" in raw:
                e, p = raw.split(":", 1)
                self.email, self.password = e.strip(), p.strip()
                self.fetcher.set_credentials(self.email, self.password)
            else:
                QMessageBox.warning(self, "No Account", "Enter mail:pass first.")
                return
        limit = self._parse_limit()
        self._set_busy(True)
        self.fetcher.request_all_folders_messages(limit)

    def _on_folder_click(self, item: QListWidgetItem):
        self._current_folder = item.text()
        self.lbl_status.setText(f"Folder: {self._current_folder}")
        self._refresh()

    def _on_message_click(self, item: QListWidgetItem):
        uid = item.data(Qt.ItemDataRole.UserRole)
        if not uid:
            return
        self.body_view.setPlainText("Loading message body…")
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

    def _export_all_messages(self):
        if not self._messages:
            QMessageBox.information(self, "No Emails", "No extracted emails to export yet.")
            return
        safe_email = (self.email or "account").replace("@", "_at_").replace(":", "_")
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Extracted Emails",
            f"mailviewer_{safe_email}_{len(self._messages)}_emails.txt",
            "Text Files (*.txt);;CSV (*.csv)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(f"# Account: {self.email}:{self.password}\n")
                fh.write(f"# Total Extracted: {len(self._messages)}\n")
                fh.write("=" * 80 + "\n")
                for idx, (uid, frm, subj, dt) in enumerate(self._messages, 1):
                    fh.write(f"[{idx}] Date: {dt} | From: {frm} | Subject: {subj}\n")
            self.lbl_status.setText(f"✅ Exported {len(self._messages):,} emails → {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"Failed to export:\n{exc}")

    def _filter_messages(self, text: str):
        text = text.lower().strip()
        visible = 0
        total = self.list_messages.count()
        self.list_messages.setUpdatesEnabled(False)
        for i in range(total):
            item = self.list_messages.item(i)
            hide = bool(text) and (text not in item.text().lower())
            item.setHidden(hide)
            if not hide:
                visible += 1
        self.list_messages.setUpdatesEnabled(True)
        if text:
            self.lbl_msg_count.setText(f"{visible:,} / {total:,} msgs")
        else:
            self.lbl_msg_count.setText(f"{total:,} msgs")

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
                self._current_folder = self.list_folders.item(i).text()
                break
        self._refresh()

    @pyqtSlot(int)
    def _on_messages_start(self, total: int):
        self._messages = []
        self.list_messages.clear()
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(0)
        else:
            self.progress.setRange(0, 0)
        self.lbl_msg_count.setText(f"0 / {total:,} msgs" if total else "0 msgs")

    @pyqtSlot(list)
    def _on_messages_batch(self, batch: list):
        search_txt = self.search_edit.text().lower().strip()
        self.list_messages.setUpdatesEnabled(False)
        for uid, frm, subj, date in batch:
            self._messages.append((uid, frm, subj, date))
            display = f"{frm or '(unknown)'}\n{subj}\n{date}"
            item = QListWidgetItem(display)
            item.setData(Qt.ItemDataRole.UserRole, uid)
            item.setFont(QFont("Segoe UI", 10))
            if search_txt and search_txt not in display.lower():
                item.setHidden(True)
            self.list_messages.addItem(item)
        self.list_messages.setUpdatesEnabled(True)
        self.lbl_msg_count.setText(f"{len(self._messages):,} msgs")

    @pyqtSlot(list)
    def _on_messages_done(self, msgs: list):
        # If batches already populated self._messages, just update final count/filter
        if not self._messages and msgs:
            self._on_messages_batch(msgs)
        self._filter_messages(self.search_edit.text())

    @pyqtSlot(int, int)
    def _on_progress(self, done: int, total: int):
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(done)

    @pyqtSlot(str, str, str, dict)
    def _on_body(self, uid: str, plain: str, html: str, headers: dict):
        self._last_plain = plain
        self._last_html  = html

        folder_line = (
            f"<b style='color:#38bdf8;'>Folder:</b> {headers.get('Folder','')}<br>"
            if headers.get("Folder") else ""
        )
        h = (
            f"<div style='color:#94a3b8;'>"
            f"{folder_line}"
            f"<b style='color:#38bdf8;'>From:</b> {headers.get('From','')}<br>"
            f"<b style='color:#38bdf8;'>To:</b> {headers.get('To','')}<br>"
            f"<b style='color:#38bdf8;'>Date:</b> {headers.get('Date','')}<br>"
            f"<b style='color:#38bdf8;'>Subject:</b> "
            f"<span style='color:#f1f5f9;'>{headers.get('Subject','')}</span>"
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
        QMessageBox.warning(self, "MailViewer Error", msg)

    @pyqtSlot()
    def _on_finished(self):
        self._set_busy(False)

    def cleanup(self):
        try:
            self.fetcher.close()
            self.fetcher.quit()
            self.fetcher.wait(2000)
        except Exception:
            pass


class InboxViewer(QDialog):
    """Standalone dialog wrapper around MailViewerWidget."""

    def __init__(self, email_addr: str = "", password: str = "", parent=None):
        super().__init__(parent)
        self.email    = email_addr
        self.password = password

        title_suffix = f" — {email_addr}" if email_addr else " — Direct Unlimited Extractor"
        self.setWindowTitle(f"{Icons.MAIL}  mailviewer{title_suffix}")
        self.setMinimumSize(1120, 720)
        self.resize(1280, 820)
        apply_dark_palette(self)
        self.setStyleSheet(ULTRA_STYLESHEET)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.viewer_widget = MailViewerWidget(email_addr, password, self)
        lay.addWidget(self.viewer_widget)

    # Expose key attributes for backwards compatibility
    @property
    def fetcher(self):
        return self.viewer_widget.fetcher

    @property
    def list_folders(self):
        return self.viewer_widget.list_folders

    @property
    def list_messages(self):
        return self.viewer_widget.list_messages

    @property
    def cmb_limit(self):
        return self.viewer_widget.cmb_limit

    def closeEvent(self, event):
        self.viewer_widget.cleanup()
        event.accept()
