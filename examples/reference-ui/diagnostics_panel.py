"""Native diagnostics controls; network work never blocks a device worker."""
from __future__ import annotations

import time
import platform
from html import escape
from PySide6.QtCore import QAbstractListModel, QModelIndex, QPointF, QSignalBlocker, QThread, QTimer, QUrl, Signal, Qt
from PySide6.QtGui import QColor, QDesktopServices, QFontDatabase, QPainter, QPen
from PySide6.QtWidgets import (QCheckBox, QComboBox, QCompleter, QDialog, QFileDialog, QFormLayout, QHBoxLayout,
                              QLabel, QLineEdit, QPushButton, QVBoxLayout)

from drone_service.application_updates import check_updates
from drone_service.diagnostics import redact
from drone_service.locations import LocationCatalog, normalize_search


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
            refresh = getattr(self.parent(), "refresh_registration_card", None)
            if callable(refresh):
                refresh()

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


class LocationListModel(QAbstractListModel):
    """Only the selected country's rows are held; no per-city Qt item objects."""
    SearchRole = int(Qt.ItemDataRole.UserRole) + 1

    def __init__(self, parent=None):
        super().__init__(parent)
        self.entries = ()

    def replace(self, entries):
        self.beginResetModel()
        self.entries = tuple((label, key, normalize_search(search)) for label, key, search in entries)
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.entries)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.entries):
            return None
        label, key, search = self.entries[index.row()]
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            return label
        if role == Qt.ItemDataRole.UserRole:
            return key
        if role == self.SearchRole:
            return search
        return None


class LocationCompleter(QCompleter):
    def splitPath(self, path):
        return [normalize_search(path)]

    def pathFromIndex(self, index):
        return index.data(Qt.ItemDataRole.DisplayRole) or ""


class LocationPicker(QComboBox):
    """Typing searches the catalog; only a selected catalog row can be saved."""
    def __init__(self, placeholder, parent=None):
        super().__init__(parent)
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.setMaxVisibleItems(12)
        self.setMinimumContentsLength(22)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setStyleSheet("QComboBox::down-arrow { image: none; }")
        self.lineEdit().setPlaceholderText(placeholder)
        self.lineEdit().setClearButtonEnabled(True)
        self.view().setUniformItemSizes(True)
        self._entries_model = LocationListModel(self)
        self.setModel(self._entries_model)
        completer = LocationCompleter(self._entries_model, self)
        completer.setCompletionRole(LocationListModel.SearchRole)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        completer.setMaxVisibleItems(12)
        completer.popup().setUniformItemSizes(True)
        self.setCompleter(completer)
        completer.activated[QModelIndex].connect(self._completed)

    def _completed(self, index):
        self.setCurrentIndex(self.findData(index.data(Qt.ItemDataRole.UserRole)))

    def paintEvent(self, event):
        super().paintEvent(event)
        # Keep the list affordance visible against the shared gray stylesheet.
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#e5e5e5" if self.isEnabled() else "#929292"), 1.6))
        x = 14 if self.layoutDirection() == Qt.LayoutDirection.RightToLeft else self.width() - 14
        y = self.height() / 2
        painter.drawLine(QPointF(x - 4, y - 2), QPointF(x, y + 2))
        painter.drawLine(QPointF(x, y + 2), QPointF(x + 4, y - 2))

    def set_entries(self, entries):
        with QSignalBlocker(self):
            self._entries_model.replace(entries)
            self.setCurrentIndex(-1)
            self.clearEditText()

    def selected_key(self):
        index = self.currentIndex()
        if index >= 0 and self.currentText() == self.itemText(index):
            return self.itemData(index)
        return None


class RegistrationDialog(QDialog):
    def __init__(self, registration, journal, uploader, words, parent=None, *, language=None):
        super().__init__(parent)
        self.registration, self.journal, self.uploader, self.words = registration, journal, uploader, words
        self.setWindowTitle(words["registration_title"])
        self.resize(650, 420)
        if parent:
            self.setLayoutDirection(parent.layoutDirection())
        layout = QVBoxLayout(self)
        note = QLabel("<p>" + escape(words["registration_note"]) + "</p>")
        note.setTextFormat(Qt.TextFormat.RichText)
        note.setWordWrap(True)
        layout.addWidget(note)
        form = QFormLayout()
        self.name = QLineEdit(registration.computer_name or platform.node())
        self.name.setMaxLength(120)
        self.country = LocationPicker(words["registration_country_placeholder"])
        self.city = LocationPicker(words["registration_choose_country_first"])
        self.country.setAccessibleName(words["registration_country"])
        self.city.setAccessibleName(words["registration_city"])
        self.city.setEnabled(False)
        self._catalog = None
        self._countries = {}
        self._cities = {}
        self._country_code = None
        self._location_error = None
        self._legacy = False
        self.language = language or getattr(parent, "language", journal.language)
        if self.language == "hi" and "Nirmala UI" in QFontDatabase.families():
            self.setStyleSheet("QWidget { font-family: 'Nirmala UI'; }")
        self.country.currentIndexChanged.connect(self._country_changed)
        self.country.editTextChanged.connect(self._country_changed)
        self._load_locations()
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
        if self._location_error:
            self.status.setText(words["registration_location_unavailable"])
        elif self._legacy:
            self.status.setText(words["registration_legacy_location"])

    def _load_locations(self):
        try:
            self._catalog = LocationCatalog()
            countries = self._catalog.countries(self.language)
            self._countries = {country.code: country for country in countries}
            self.country.set_entries(
                (f"{country.display_name(self.language)} ({country.code})", country.code,
                 " ".join((country.code, country.name, country.native, *country.translations.values(), *country.aliases)))
                for country in countries)
            saved = normalize_search(self.registration.country)
            matches = [country for country in countries if saved and saved in {
                normalize_search(value) for value in (country.code, country.name, country.native,
                                                       *country.translations.values(), *country.aliases)}]
            if len(matches) == 1:
                self.country.setCurrentIndex(self.country.findData(matches[0].code))
                city_text = normalize_search(self.registration.city)
                matching = [city for city in self._cities.values() if city_text and city_text == normalize_search(city.label)]
                if not matching:
                    matching = [city for city in self._cities.values() if city_text and city_text == normalize_search(city.name)]
                if not matching and matches[0].code == "TR":
                    # The previous catalog labelled province centres twice, e.g.
                    # "Istanbul — İstanbul". Restore only identical centre/province
                    # names; an old district is left visible for the user to review.
                    parts = self.registration.city.split(" — ")
                    if len(parts) == 2 and normalize_search(parts[0]) == normalize_search(parts[1]):
                        matching = [city for city in self._cities.values()
                                    if normalize_search(city.name) == normalize_search(parts[1])]
                if len(matching) == 1:
                    self.city.setCurrentIndex(self.city.findData(matching[0].id))
                elif self.registration.city:
                    self.city.setEditText(self.registration.city)
                    self._legacy = True
            elif self.registration.country or self.registration.city:
                self.country.setEditText(self.registration.country)
                self.city.setEditText(self.registration.city)
                self._legacy = True
        except (OSError, ValueError) as error:
            self._location_error = error
            self.country.setEnabled(False)
            self.city.setEnabled(False)
            self.country.setEditText(self.registration.country)
            self.city.setEditText(self.registration.city)

    def _country_changed(self, *_):
        code = self.country.selected_key()
        if code == self._country_code:
            return
        self._country_code = code
        self._cities = {}
        self.city.set_entries(())
        self.city.setEnabled(False)
        self.city.lineEdit().setPlaceholderText(self.words["registration_choose_country_first"])
        if code is None:
            return
        try:
            cities = self._catalog.cities(code)
            self._cities = {city.id: city for city in cities}
            self.city.set_entries((city.label, city.id, city.label) for city in cities)
            self.city.setEnabled(bool(cities))
            self.city.lineEdit().setPlaceholderText(self.words[
                "registration_city_placeholder" if cities else "registration_no_cities"])
            self._location_error = None
        except (OSError, ValueError) as error:
            self._location_error = error
            self.city.lineEdit().setPlaceholderText(self.words["registration_location_unavailable"])

    def _location_values(self):
        if self._location_error:
            raise ValueError(self.words["registration_location_unavailable"])
        country = self._countries.get(self.country.selected_key())
        city = self._cities.get(self.city.selected_key())
        if ((self.country.currentText().strip() and country is None)
                or (self.city.currentText().strip() and city is None)
                or (city is not None and country is None)):
            raise ValueError(self.words["registration_location_invalid"])
        return country.name if country else "", city.label if city else ""

    def save(self):
        try:
            country, city = self._location_values()
        except ValueError as error:
            self.status.setText(str(error))
            return False
        return self._persist(country, city)

    def _persist(self, country, city):
        try:
            self.registration.save(self.consent.isChecked(), self.name.text(), country, city)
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
        if not self._persist(self.registration.country, self.registration.city):
            # A broken settings disk must not lock the user in onboarding.
            self.registration.consented = False
            self.journal.installation_id = None
            self.uploader.registration = None
            self.journal.last_error = self.words["registration_error"]
            super().reject()

    def reject(self):
        # X/Escape is dismissal, not a recorded answer. Only Save or Skip
        # persists prompted=True; a first-time dismissal can be asked again.
        super().reject()
