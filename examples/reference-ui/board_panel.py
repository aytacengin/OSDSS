"""Embedded, read-only PCB/PDF library. No file is rendered until selected.

The host supplies a local library root and translated captions. Collection
labels describe the source folders, not verified hardware revision matches.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re

from drone_service.ui_progress import OperationProgress

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QPushButton, QScrollArea, QSpinBox,
    QSplitter, QStackedWidget, QTabBar, QVBoxLayout, QWidget)

MAX_PDF_PIXELS = 10_000_000
DEFAULT_WORDS = {
    "board_open": "Open PCB/PDF file", "board_library": "Board library",
    "board_no_files": "No board files for this model.",
    "board_select_file": "Select a file from the library or open a local PCB/PDF.",
    "board_loading": "Loading board…", "board_loaded": "Document loaded",
    "board_error": "Document could not be opened", "board_page": "Page",
    "board_previous": "Previous", "board_next": "Next", "board_files": "Files",
    "board_library_scope": "Folder labels identify the collection; check the board revision.",
    "board_controls_note": "PCB controls are available in English and Turkish; other interface languages use English controls.",
    "board_choose_model": "Select a model", "board_model": "Drone model",
    "board_type": "Document type", "board_tab_pcb": "PCB", "board_tab_pdf": "PDF",
    "board_no_kind_files": "No {kind} files in this model collection.",
    "board_local_file": "Local file",
    "board_files_toggle": "Files", "board_expand_view": "Expand view",
    "board_restore_view": "Restore view",
}


def library_path(root, relative):
    """Resolve a manifest path without permitting a drive, traversal or symlink escape."""
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative or "\x00" in relative:
        raise ValueError("Invalid board-library path")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(part in {"", ".", ".."} for part in relative.split("/")):
        raise ValueError("Board-library path must be a relative file path")
    root = Path(root).resolve()
    path = root.joinpath(*pure.parts).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError("Board-library path escapes the library")
    return path


def read_library(root):
    """Read metadata only; listed board files are not opened by this function."""
    manifest = Path(root) / "manifest.json"
    if not manifest.exists():
        return []
    if manifest.stat().st_size > 2 * 1024 * 1024:
        raise ValueError("Board-library manifest is too large")
    value = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != 1 or not isinstance(value.get("files"), list):
        raise ValueError("Unsupported board-library manifest")
    seen, records = set(), []
    for record in value["files"]:
        if not isinstance(record, dict):
            raise ValueError("Invalid board-library record")
        path = library_path(root, record.get("path"))
        key = record["path"].casefold()
        if key in seen:
            raise ValueError("Duplicate board-library path")
        seen.add(key)
        if path.suffix.lower() not in {"pcb": {".pcb", ".kicad_pcb"}, "pdf": {".pdf"}}.get(record.get("kind"), set()):
            raise ValueError("Invalid board-library file kind")
        if record.get("filename") != path.name or not isinstance(record.get("model_label"), str):
            raise ValueError("Invalid board-library filename or model label")
        profiles = record.get("profile_ids")
        if not isinstance(profiles, list) or not all(isinstance(item, str) and item for item in profiles):
            raise ValueError("Invalid board-library profile labels")
        if type(record.get("size_bytes")) is not int or record["size_bytes"] < 1:
            raise ValueError("Invalid board-library file size")
        if not isinstance(record.get("sha256"), str) or not re.fullmatch(r"[0-9a-fA-F]{64}", record["sha256"]):
            raise ValueError("Invalid board-library SHA256")
        records.append(dict(record))
    return sorted(records, key=lambda item: (item["model_label"].casefold(), item["filename"].casefold()))


def verify_library_file(root, record):
    path = library_path(root, record["path"])
    if path.stat().st_size != record["size_bytes"]:
        raise ValueError("Board-library file size does not match the manifest")
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != record["sha256"].lower():
        raise ValueError("Board-library SHA256 does not match the manifest")
    return path


def pdf_render_scale(width, height):
    """Choose a <=144 dpi render with a hard ten-million-pixel page budget."""
    if not all(math.isfinite(value) and value > 0 for value in (width, height)):
        raise ValueError("Invalid PDF page dimensions")
    area = width * height
    if not math.isfinite(area):
        raise ValueError("PDF page dimensions are too large")
    scale = min(2.0, math.sqrt(MAX_PDF_PIXELS / area))
    for _ in range(8):
        pixels = math.ceil(width * scale) * math.ceil(height * scale)
        if pixels <= MAX_PDF_PIXELS:
            return scale
        scale *= math.sqrt(MAX_PDF_PIXELS / pixels) * 0.99
    raise ValueError("PDF page cannot be rendered within the pixel limit")


def render_pdf_page(path, page_index=0):
    """Render one local page and release all PDF/PIL resources before returning."""
    import pypdfium2 as pdfium
    document = pdfium.PdfDocument(str(path))
    try:
        count = len(document)
        if not 0 <= page_index < count:
            raise ValueError("PDF page is out of range")
        page = document[page_index]
        try:
            scale = pdf_render_scale(*page.get_size())
            bitmap = page.render(scale=scale)
            try:
                original = bitmap.to_pil()
                try:
                    rgb = original.convert("RGB")
                    try:
                        width, height = rgb.size
                        if width * height > MAX_PDF_PIXELS:
                            raise ValueError("PDF render exceeds the pixel limit")
                        image = QImage(rgb.tobytes(), width, height, width * 3, QImage.Format.Format_RGB888).copy()
                    finally:
                        rgb.close()
                finally:
                    original.close()
            finally:
                bitmap.close()
        finally:
            page.close()
    finally:
        document.close()
    return image, count


class BoardPanel(QWidget):
    expanded_view_changed = Signal(bool)

    def __init__(self, profile_id, words, library_root, parent=None, *, language=None):
        super().__init__(parent)
        self.profile_id = profile_id
        self.words = {**DEFAULT_WORDS, **words}
        self.library_root = Path(library_root)
        self.board_widget = None
        self.current_path = None
        self._pdf_path = None
        self._pdf_page = 0
        self._pdf_count = 0
        self._busy = False
        self._collection_chosen = False
        self._fit_timer = QTimer(self)
        self._fit_timer.setSingleShot(True)
        self._fit_timer.timeout.connect(self._fit_visible_board)
        requested_language = language or getattr(parent, "language", None)
        self._language = "tr" if requested_language == "tr" or (requested_language is None and words.get("board_open") == "PCB/PDF dosyası aç") else "en"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        top = QHBoxLayout()
        self.open_button = QPushButton(self.words["board_open"])
        self.open_button.clicked.connect(self.open_local_file)
        self.filter_picker = QComboBox()
        self.filter_picker.setAccessibleName(self.words["board_model"])
        top.addWidget(QLabel(self.words["board_model"]))
        top.addWidget(self.filter_picker, 1)
        top.addWidget(self.open_button)
        top.addStretch(1)
        self.count_label = QLabel()
        top.addWidget(self.count_label)
        layout.addLayout(top)
        self.kind_tabs = QTabBar()
        self.kind_tabs.setAccessibleName(self.words["board_type"])
        self.kind_tabs.setExpanding(False)
        for kind in ("pcb", "pdf"):
            index = self.kind_tabs.addTab(self.words["board_tab_" + kind])
            self.kind_tabs.setTabData(index, kind)
        self.kind_tabs.setStyleSheet(
            "QTabBar::tab { color: #526770; background: #f3f6f7; padding: 6px 20px; "
            "border: 1px solid #dce3e7; border-bottom: 2px solid #dce3e7; }"
            "QTabBar::tab:selected { color: #0b625b; background: #e0f1ed; border-bottom: 2px solid #0f8074; }"
            "QTabBar::tab:hover { background: #edf5f4; }")
        document_toolbar = QHBoxLayout()
        document_toolbar.addWidget(self.kind_tabs)
        document_toolbar.addStretch(1)
        self.files_toggle = QPushButton(self.words["board_files_toggle"])
        self.files_toggle.setCheckable(True)
        self.files_toggle.setChecked(True)
        self.files_toggle.toggled.connect(self._files_toggled)
        self.files_toggle.setStyleSheet("QPushButton:checked { background: #e0f1ed; border-color: #8ab5ae; }")
        document_toolbar.addWidget(self.files_toggle)
        self.expand_button = QPushButton(self.words["board_expand_view"])
        self.expand_button.setCheckable(True)
        self.expand_button.toggled.connect(self._expanded_changed)
        document_toolbar.addWidget(self.expand_button)
        layout.addLayout(document_toolbar)
        scope = QLabel(self.words["board_library_scope"])
        scope.setWordWrap(True)
        layout.addWidget(scope)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.file_list = QListWidget()
        self.file_list.setAccessibleName(self.words["board_files"])
        self.file_list.setMinimumWidth(180)
        self.file_list.setMaximumWidth(430)
        self.file_list.setWordWrap(False)
        self.file_list.setTextElideMode(Qt.TextElideMode.ElideMiddle)
        self.file_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.file_list.itemClicked.connect(self._load_item)
        self.file_list.itemActivated.connect(self._load_item)
        split.addWidget(self.file_list)
        self.stack = QStackedWidget()
        self.empty_label = QLabel(self.words["board_select_file"])
        self.empty_label.setWordWrap(True)
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stack.addWidget(self.empty_label)
        self.pdf_view = QWidget()
        pdf_layout = QVBoxLayout(self.pdf_view)
        pdf_layout.setContentsMargins(0, 0, 0, 0)
        navigation = QHBoxLayout()
        self.previous_button = QPushButton(self.words["board_previous"])
        self.next_button = QPushButton(self.words["board_next"])
        self.page_picker = QSpinBox()
        self.page_picker.setRange(1, 1)
        self.page_picker.setPrefix(self.words["board_page"] + " ")
        self.page_total = QLabel()
        self.previous_button.clicked.connect(lambda: self._show_pdf_page(self._pdf_page - 1))
        self.next_button.clicked.connect(lambda: self._show_pdf_page(self._pdf_page + 1))
        self.page_picker.valueChanged.connect(lambda value: self._show_pdf_page(value - 1))
        for widget in (self.previous_button, self.page_picker, self.page_total, self.next_button):
            navigation.addWidget(widget)
        navigation.addStretch(1)
        pdf_layout.addLayout(navigation)
        scroll = QScrollArea()
        scroll.setWidgetResizable(False)
        scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_image = QLabel()
        self.pdf_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll.setWidget(self.pdf_image)
        pdf_layout.addWidget(scroll, 1)
        self.stack.addWidget(self.pdf_view)
        split.addWidget(self.stack)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([240, 1000])
        layout.addWidget(split, 1)
        self.controls_note = QLabel(self.words["board_controls_note"])
        self.controls_note.setWordWrap(True)
        self.controls_note.hide()
        layout.addWidget(self.controls_note)
        self.status = QLabel(self.words["board_select_file"])
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.status)
        self.progress = OperationProgress()
        layout.addWidget(self.progress)
        error = None
        try:
            self.records = read_library(self.library_root)
        except (OSError, ValueError, TypeError) as failure:
            self.records = []
            error = failure
        self.filter_picker.addItem(self.words["board_choose_model"], None)
        for collection in sorted({record["model_label"] for record in self.records}, key=str.casefold):
            self.filter_picker.addItem(collection, collection)
        self.set_profile(profile_id)
        self.filter_picker.currentIndexChanged.connect(self._collection_changed)
        self.kind_tabs.currentChanged.connect(self._populate)
        if error is not None:
            self._error(error)

    def set_profile(self, profile_id):
        """Offer one unambiguous collection; device detection never overrides browsing."""
        self.profile_id = profile_id
        if self._collection_chosen:
            return
        matches = {record["model_label"] for record in self.records
                   if profile_id and profile_id in record["profile_ids"]}
        selected = next(iter(matches)) if len(matches) == 1 else None
        index = self.filter_picker.findData(selected)
        changed = index != self.filter_picker.currentIndex()
        self.filter_picker.blockSignals(True)
        self.filter_picker.setCurrentIndex(index)
        self.filter_picker.blockSignals(False)
        self._populate(clear=changed or self.current_path is None)

    def browsing_selection(self):
        return (self.filter_picker.currentData(),
                self.kind_tabs.tabData(self.kind_tabs.currentIndex()), self._collection_chosen)

    def restore_browsing_selection(self, selection):
        collection, kind, chosen = selection
        index = self.filter_picker.findData(collection)
        if index < 0 or kind not in {"pcb", "pdf"}:
            return
        self.filter_picker.blockSignals(True)
        self.kind_tabs.blockSignals(True)
        self.filter_picker.setCurrentIndex(index)
        self.kind_tabs.setCurrentIndex(0 if kind == "pcb" else 1)
        self.filter_picker.blockSignals(False)
        self.kind_tabs.blockSignals(False)
        self._collection_chosen = chosen
        self._populate()

    def _collection_changed(self, *_):
        self._collection_chosen = True
        self._populate()

    def set_files_visible(self, visible):
        self.files_toggle.setChecked(bool(visible))
        self.file_list.setVisible(bool(visible))

    def _files_toggled(self, visible):
        self.file_list.setVisible(visible)
        self.schedule_view_fit()

    def schedule_view_fit(self):
        """Fit after deliberate workspace changes, never on unrelated resizing."""
        self._fit_timer.start(0)

    def _fit_visible_board(self):
        if self.board_widget is not None and self.stack.currentWidget() is self.board_widget:
            self.board_widget.fit_board()

    def set_expanded_view(self, expanded):
        self.expand_button.blockSignals(True)
        self.expand_button.setChecked(bool(expanded))
        self.expand_button.blockSignals(False)
        self.expand_button.setText(self.words["board_restore_view" if expanded else "board_expand_view"])

    def _expanded_changed(self, expanded):
        self.set_expanded_view(expanded)
        self.expanded_view_changed.emit(expanded)
        self.schedule_view_fit()

    def _clear_document(self):
        self.current_path = None
        self._pdf_path = None
        self._pdf_page = self._pdf_count = 0
        self.pdf_image.clear()
        self.page_picker.blockSignals(True)
        self.page_picker.setRange(1, 1)
        self.page_picker.setValue(1)
        self.page_picker.blockSignals(False)
        self.page_total.clear()
        self.previous_button.setEnabled(False)
        self.next_button.setEnabled(False)
        self.stack.setCurrentWidget(self.empty_label)
        if self.board_widget is not None:
            self.stack.removeWidget(self.board_widget)
            self.board_widget.deleteLater()
            self.board_widget = None
        self.controls_note.hide()

    def _populate(self, *_, clear=True):
        selected = self.filter_picker.currentData()
        kind = self.kind_tabs.tabData(self.kind_tabs.currentIndex())
        if clear:
            self._clear_document()
            self.set_files_visible(True)
        self.file_list.clear()
        for record in self.records:
            if selected is None or record["model_label"] != selected or record["kind"] != kind:
                continue
            item = QListWidgetItem(f"{record['filename']}\n{record['model_label']}")
            item.setData(Qt.ItemDataRole.UserRole, record)
            item.setToolTip(record["path"])
            self.file_list.addItem(item)
        self.count_label.setText(f"{self.words['board_files']}: {self.file_list.count()}")
        hint = (self.words["board_choose_model"] if selected is None else
                self.words["board_select_file"] if self.file_list.count() else
                self.words["board_no_kind_files"].format(kind=self.words["board_tab_" + kind]))
        self.empty_label.setText(hint)
        if clear:
            self.status.setText(hint)

    def _select_document(self, record, kind):
        # A local file has no inferred aircraft association. Library membership
        # is based on an exact manifest path, never a name/model guess.
        self.restore_browsing_selection((record["model_label"] if record else None, kind, True))

    def _set_busy(self, busy):
        self._busy = busy
        if busy:
            self.progress.waiting()
            self.progress.repaint()
        else:
            self.progress.hide()
        for control in (self.open_button, self.filter_picker, self.kind_tabs, self.file_list,
                        self.page_picker, self.files_toggle, self.expand_button):
            control.setEnabled(not busy)
        self.previous_button.setEnabled(not busy and self._pdf_page > 0)
        self.next_button.setEnabled(not busy and self._pdf_page + 1 < self._pdf_count)

    def _error(self, error):
        self.status.setText(f"{self.words['board_error']}: {error}")
        journal = getattr(self.window(), "journal", None)
        if journal is not None:
            journal.record("board_reader_error", status="failed", error=error)

    def _load_item(self, item):
        self.load_file(self.library_root / item.data(Qt.ItemDataRole.UserRole)["path"],
                       record=item.data(Qt.ItemDataRole.UserRole))

    def open_local_file(self):
        if self._busy:
            return
        path, _ = QFileDialog.getOpenFileName(self, self.words["board_open"], "", "PCB / PDF (*.pcb *.kicad_pcb *.pdf)")
        if path:
            self.load_file(path)

    def load_file(self, path, *, record=None):
        if self._busy:
            return False
        self._set_busy(True)
        self.status.setText(self.words["board_loading"])
        candidate = None
        journal = getattr(self.window(), "journal", None)
        operation = journal.begin("board-open") if journal is not None else None
        try:
            if record is None:
                target = Path(path).resolve()
                record = next((item for item in self.records
                               if library_path(self.library_root, item["path"]) == target), None)
            path = verify_library_file(self.library_root, record) if record is not None else Path(path).resolve()
            self.progress.counted(1, 3)
            self.progress.repaint()
            if path.suffix.lower() in {".pcb", ".kicad_pcb"}:
                from drone_service.board_widget import BoardWidget
                candidate = BoardWidget(language=self._language)
                candidate.load_file(path)
                self._select_document(record, "pcb")
                self.stack.addWidget(candidate)
                self.stack.setCurrentWidget(candidate)
                self.board_widget = candidate
                candidate = None
                self._pdf_path = None
                self.controls_note.hide()
            elif path.suffix.lower() == ".pdf":
                image, count = render_pdf_page(path)
                self._select_document(record, "pdf")
                self._pdf_path = path
                self._apply_pdf_page(image, count, 0)
                self.stack.setCurrentWidget(self.pdf_view)
                self.controls_note.hide()
            else:
                raise ValueError("Only PCB and PDF files can be opened")
            self.progress.counted(2, 3)
            self.progress.repaint()
            self.current_path = path
            for index in range(self.file_list.count()):
                item = self.file_list.item(index)
                listed = item.data(Qt.ItemDataRole.UserRole)
                if library_path(self.library_root, listed["path"]) == path:
                    self.file_list.setCurrentItem(item)
                    self.file_list.scrollToItem(item)
                    break
            attribution = self.words["board_local_file"] + " · " if record is None else ""
            self.status.setText(f"{attribution}{self.words['board_loaded']}: {path.name}")
            self.set_files_visible(False)
            if operation is not None:
                operation.finish()
            return True
        except Exception as error:
            if operation is not None:
                operation.finish(error=error)
            if candidate is not None:
                candidate.deleteLater()
            self._error(error)
            return False
        finally:
            self._set_busy(False)

    def _apply_pdf_page(self, image, count, index):
        self._pdf_page, self._pdf_count = index, count
        self.pdf_image.setPixmap(QPixmap.fromImage(image))
        self.pdf_image.resize(image.size())
        self.page_picker.blockSignals(True)
        self.page_picker.setRange(1, count)
        self.page_picker.setValue(index + 1)
        self.page_picker.blockSignals(False)
        self.page_total.setText(f"/ {count}")

    def _show_pdf_page(self, index):
        if self._busy or self._pdf_path is None or not 0 <= index < self._pdf_count:
            return
        self._set_busy(True)
        try:
            image, count = render_pdf_page(self._pdf_path, index)
            self._apply_pdf_page(image, count, index)
            attribution = self.words["board_local_file"] + " · " if self.filter_picker.currentData() is None else ""
            self.status.setText(f"{attribution}{self.words['board_loaded']}: {self._pdf_path.name}")
        except Exception as error:
            self.page_picker.blockSignals(True)
            self.page_picker.setValue(self._pdf_page + 1)
            self.page_picker.blockSignals(False)
            self._error(error)
        finally:
            self._set_busy(False)
