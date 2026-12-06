"""Native diagnostics controls; network work never blocks a device worker."""
from __future__ import annotations

import time
import platform
from PySide6.QtCore import QThread, QTimer, QUrl, Signal, Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout,
                              QLabel, QLineEdit, QPushButton, QVBoxLayout)

from drone_service.application_updates import check_updates
from drone_service.diagnostics import redact


class DiagnosticTask(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, function, parent=None):
        super().__init__(parent)
        self.function = function

    def run(self):
        try:
            self.completed.emit(self.function())
        except Exception as error:
            self.failed.emit(redact(error))


class UploadController:
    """GUI-owned lifecycle, opt-in upload, finite requests and a five-minute retry."""
    def __init__(self, journal, parent, registration=None):
        self.journal, self.parent = journal, parent
        self.worker = None
        self.next_try = 0
        self.last_sent = None
        self.registration = registration
        self.registration_due = 0
        self.timer = QTimer(parent)
        self.timer.setInterval(30000)
        self.timer.timeout.connect(self.send)
        self.timer.start()

    def send(self):
        if self.worker is not None or not self.journal.endpoint or time.monotonic() < self.next_try:
            return
        register = bool(self.registration and self.registration.consented and time.monotonic() >= self.registration_due)
        if not register and (not self.journal.sharing or not self.journal.pending_count):
            return
        def transfer():
            if register:
                self.registration.send(self.journal.endpoint, self.journal.source_commit)
                self.registration_due = time.monotonic() + 900
            return self.journal.send_pending()
        worker = DiagnosticTask(transfer, self.parent)
        self.worker = worker
        worker.completed.connect(self._success)
        worker.failed.connect(self._failure)
        worker.finished.connect(self._finished)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _success(self, sent):
        self.last_sent = sent

    def _failure(self, message):
        self.next_try = time.monotonic() + 300
        self.journal.last_share_error = message

    def _finished(self):
        self.worker = None
        if getattr(self.parent, "_closing", False):
            self.parent.close()


class DiagnosticsDialog(QDialog):
    def __init__(self, journal, uploader, words, parent=None):
        super().__init__(parent)
        self.journal, self.uploader, self.words = journal, uploader, words
        self.worker = None
        self.update_url = None
        self.setWindowTitle(words["diagnostics_title"])
        self.resize(760, 540)
        if parent:
            self.setLayoutDirection(parent.centralWidget().layoutDirection())
        layout = QVBoxLayout(self)
        explanation = QLabel(words["diagnostics_local"])
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        form = QFormLayout()
        self.endpoint = QLineEdit(journal.endpoint)
        self.endpoint.setPlaceholderText("https://djiservicetool.com/api/osdss/diagnostics")
        form.addRow(words["diagnostics_endpoint"], self.endpoint)
        self.sharing = QCheckBox(words["diagnostics_share"])
        self.sharing.setChecked(journal.sharing)
        form.addRow(self.sharing)
        layout.addLayout(form)
        row = QHBoxLayout()
        self.save_button = QPushButton(words["diagnostics_save"])
        self.save_button.clicked.connect(self.save)
        row.addWidget(self.save_button)
        self.send_button = QPushButton(words["diagnostics_send"])
        self.send_button.clicked.connect(uploader.send)
        row.addWidget(self.send_button)
        layout.addLayout(row)
        local = QHBoxLayout()
        open_button = QPushButton(words["diagnostics_open"])
        open_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(journal.log_dir))))
        local.addWidget(open_button)
        export_button = QPushButton(words["diagnostics_export"])
        export_button.clicked.connect(self.export)
        local.addWidget(export_button)
        layout.addLayout(local)
        if uploader.registration is not None:
            self.registration_button = QPushButton(words["registration_manage"])
            self.registration_button.clicked.connect(self.manage_registration)
            layout.addWidget(self.registration_button)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        self.pending = QLabel()
        layout.addWidget(self.pending)
        layout.addStretch()
        note = QLabel(words["updates_note"])
        note.setWordWrap(True)
        layout.addWidget(note)
        row = QHBoxLayout()
        self.check_button = QPushButton(words["updates_check"])
        self.check_button.clicked.connect(self.check)
        row.addWidget(self.check_button)
        self.open_update = QPushButton(words["updates_open"])
        self.open_update.setEnabled(False)
        self.open_update.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self.update_url)))
        row.addWidget(self.open_update)
        layout.addLayout(row)
        self.update_status = QLabel()
        self.update_status.setWordWrap(True)
        self.update_status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.update_status)
        footer = QHBoxLayout()
        author = QLabel('<a href="https://github.com/aytacengin/OSDSS">coder: aytacengin</a>')
        author.setOpenExternalLinks(True)
        footer.addWidget(author)
        footer.addStretch()
        close = QPushButton(words["diagnostics_close"])
        close.clicked.connect(self.reject)
        footer.addWidget(close)
        layout.addLayout(footer)
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.refresh)
        self.timer.start()
        self.refresh()

    def refresh(self):
        message = self.journal.last_error or self.journal.last_share_error
        delivered = self.words["diagnostics_sent"] + f": {self.uploader.last_sent}" if self.uploader.last_sent else self.words["diagnostics_idle"]
        self.status.setText(self.words["diagnostics_error"] + ": " + message if message else delivered)
        self.pending.setText(f"{self.words['diagnostics_pending']}: {self.journal.pending_count}")
        self.send_button.setEnabled(self.journal.sharing and bool(self.journal.endpoint) and self.uploader.worker is None
                                    and time.monotonic() >= self.uploader.next_try and self.journal.pending_count > 0)
        self.save_button.setEnabled(self.uploader.worker is None)
        if hasattr(self, "registration_button"):
            self.registration_button.setEnabled(self.uploader.worker is None)

    def manage_registration(self):
        dialog = RegistrationDialog(self.uploader.registration, self.journal, self.uploader, self.words, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def save(self):
        try:
            self.journal.configure_sharing(self.sharing.isChecked(), self.endpoint.text())
            self.journal.record("diagnostics_settings_changed")
            self.uploader.next_try = 0
            self.refresh()
        except (ValueError, OSError) as error:
            self.status.setText(self.words["diagnostics_error"] + ": " + redact(error))

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, self.words["diagnostics_export"], "OSDSS-diagnostics.zip", "ZIP (*.zip)")
        if path:
            try:
                self.journal.export(path)
                self.status.setText(self.words["diagnostics_saved"])
            except (OSError, ValueError) as error:
                self.status.setText(self.words["diagnostics_error"] + ": " + redact(error))

    def check(self):
        if self.worker is not None:
            return
        self.check_button.setEnabled(False)
        self.open_update.setEnabled(False)
        self.update_status.setText(self.words["updates_checking"])
        worker = DiagnosticTask(lambda: check_updates(self.journal.source_commit, self.journal.root / "update-cache.json"), self)
        self.worker = worker
        worker.completed.connect(self._checked)
        worker.failed.connect(self._failed)
        worker.finished.connect(self._finished)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _checked(self, result):
        self.update_status.setText(self.words["updates_" + result["status"]])
        self.update_url = result["url"]
        self.open_update.setEnabled(True)

    def _failed(self, message):
        self.update_status.setText(self.words["diagnostics_error"] + ": " + message)
        self.journal.record("update_check_failed", status="failed", error=message)

    def _finished(self):
        self.worker = None
        self.check_button.setEnabled(True)

    def reject(self):
        if self.worker is not None:
            self.update_status.setText(self.words["diagnostics_busy"])
            return
        super().reject()

    def closeEvent(self, event):
        if self.worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)


class RegistrationDialog(QDialog):
    def __init__(self, registration, journal, uploader, words, parent=None):
        super().__init__(parent)
        self.registration, self.journal, self.uploader, self.words = registration, journal, uploader, words
        self.setWindowTitle(words["registration_title"])
        self.resize(650, 420)
        if parent:
            self.setLayoutDirection(parent.layoutDirection())
        layout = QVBoxLayout(self)
        note = QLabel(words["registration_note"])
        note.setWordWrap(True)
        layout.addWidget(note)
        form = QFormLayout()
        self.name = QLineEdit(registration.computer_name or platform.node())
        self.name.setMaxLength(120)
        self.country = QLineEdit(registration.country)
        self.country.setMaxLength(80)
        self.city = QLineEdit(registration.city)
        self.city.setMaxLength(120)
        form.addRow(words["registration_name"], self.name)
        form.addRow(words["registration_country"], self.country)
        form.addRow(words["registration_city"], self.city)
        layout.addLayout(form)
        self.consent = QCheckBox(words["registration_consent"])
        self.consent.setChecked(registration.consented)
        layout.addWidget(self.consent)
        self.status = QLabel(words["registration_pending"] if not journal.endpoint else "")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        skip = QPushButton(words["registration_skip"])
        skip.clicked.connect(self.skip)
        buttons.addWidget(skip)
        save = QPushButton(words["registration_save"])
        save.clicked.connect(self.save)
        buttons.addWidget(save)
        layout.addLayout(buttons)
        author = QLabel('<a href="https://github.com/aytacengin/OSDSS">coder: aytacengin</a>')
        author.setOpenExternalLinks(True)
        layout.addWidget(author)

    def save(self):
        try:
            self.registration.save(self.consent.isChecked(), self.name.text(), self.country.text(), self.city.text())
            self.journal.installation_id = self.registration.installation_id if self.registration.consented else None
            self.uploader.registration_due = 0
            self.uploader.next_try = 0
            self.journal.record("registration_preference_changed")
            self.accept()
            self.uploader.send()
            return True
        except (OSError, ValueError) as error:
            self.status.setText(self.words["registration_error"] + ": " + redact(error))
            return False

    def skip(self):
        self.consent.setChecked(False)
        if not self.save():
            # A broken settings disk must not lock the user in onboarding.
            self.registration.consented = False
            self.journal.installation_id = None
            self.uploader.registration = None
            self.journal.last_error = self.words["registration_error"]
            super().reject()

    def reject(self):
        if not self.registration.prompted:
            self.skip()
        else:
            super().reject()
