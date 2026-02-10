"""PDF Compressor - PyQt6 메인 윈도우 UI"""

import os
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QButtonGroup,
    QGroupBox,
    QProgressBar,
    QLabel,
    QFileDialog,
    QAbstractItemView,
    QMessageBox,
    QComboBox,
)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QIcon

from presets import PRESETS, PRESET_ORDER
from compressor import CompressionWorker
from translations import tr, set_language, get_language, LANGUAGES


def _get_asset_path(filename: str) -> str:
    """PyInstaller 번들 또는 개발 환경에서 assets 경로 반환"""
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent
    return str(base / "assets" / filename)


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


# 프리셋별 번역 키, 스펙, 색상
_PRESET_META = {
    "/screen": ("preset_screen", "preset_screen_desc", "72 DPI · Q35", "#ef4444"),
    "/ebook": ("preset_ebook", "preset_ebook_desc", "150 DPI · Q60", "#f59e0b"),
    "/printer": ("preset_printer", "preset_printer_desc", "300 DPI · Q85", "#3b82f6"),
    "/prepress": ("preset_prepress", "preset_prepress_desc", "300 DPI · Q95", "#8b5cf6"),
}

_CARD_STYLE = """
    QPushButton {{
        font-size: 13px;
        padding: 10px 6px;
        border: 2px solid #d1d5db;
        border-radius: 8px;
        background-color: #f9fafb;
        color: #374151;
        text-align: center;
    }}
    QPushButton:hover {{
        border-color: {color};
        background-color: {bg_hover};
    }}
    QPushButton:checked {{
        border-color: {color};
        background-color: {bg_checked};
        color: {color};
        font-weight: bold;
    }}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.file_list: list[str] = []
        self.worker: CompressionWorker | None = None

        # 저장된 언어 설정 복원
        settings = QSettings("PDFCompressor", "PDFCompressor")
        saved_lang = settings.value("language", "en")
        set_language(saved_lang)

        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle(tr("window_title"))
        self.setWindowIcon(QIcon(_get_asset_path("icon.png")))
        self.setMinimumSize(700, 580)
        self.resize(760, 640)
        self.setAcceptDrops(True)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        # ── 상단 버튼 바 ──
        btn_layout = QHBoxLayout()

        self.btn_add_files = QPushButton()
        self.btn_add_files.setMinimumHeight(32)
        self.btn_add_files.clicked.connect(self._on_add_files)

        self.btn_add_folder = QPushButton()
        self.btn_add_folder.setMinimumHeight(32)
        self.btn_add_folder.clicked.connect(self._on_add_folder)

        self.btn_clear = QPushButton()
        self.btn_clear.setMinimumHeight(32)
        self.btn_clear.clicked.connect(self._on_clear)

        # 언어 선택
        self.lang_combo = QComboBox()
        self.lang_combo.setMinimumHeight(32)
        self.lang_combo.setFixedWidth(100)
        for code, label in LANGUAGES:
            self.lang_combo.addItem(label, code)
        # 현재 언어에 맞게 선택
        current_idx = next(
            (i for i, (c, _) in enumerate(LANGUAGES) if c == get_language()), 0
        )
        self.lang_combo.setCurrentIndex(current_idx)
        self.lang_combo.currentIndexChanged.connect(self._on_language_changed)

        btn_layout.addWidget(self.btn_add_files)
        btn_layout.addWidget(self.btn_add_folder)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addWidget(self.lang_combo)
        layout.addLayout(btn_layout)

        # ── 파일 테이블 ──
        self.table = QTableWidget(0, 4)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setAlternatingRowColors(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setStyleSheet("QTableWidget { font-size: 13px; }")
        layout.addWidget(self.table, stretch=1)

        self.drop_hint = QLabel()
        self.drop_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_hint.setStyleSheet("color: #888; font-size: 12px; padding: 4px;")
        layout.addWidget(self.drop_hint)

        # ── 프리셋 선택 (카드형 토글 버튼) ──
        self.preset_group = QGroupBox()
        preset_layout = QHBoxLayout()
        preset_layout.setSpacing(6)
        self.preset_buttons = QButtonGroup(self)
        self.preset_buttons.setExclusive(True)

        for i, key in enumerate(PRESET_ORDER):
            _, _, specs, color = _PRESET_META[key]

            btn = QPushButton()
            btn.setCheckable(True)
            btn.setMinimumHeight(72)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setProperty("preset_key", key)

            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            bg_hover = f"rgba({r},{g},{b},0.06)"
            bg_checked = f"rgba({r},{g},{b},0.10)"

            btn.setStyleSheet(
                _CARD_STYLE.format(
                    color=color, bg_hover=bg_hover, bg_checked=bg_checked
                )
            )

            if i == 0:
                btn.setChecked(True)

            self.preset_buttons.addButton(btn, i)
            preset_layout.addWidget(btn)

        self.preset_group.setLayout(preset_layout)
        layout.addWidget(self.preset_group)

        # ── 진행률 ──
        progress_layout = QVBoxLayout()

        prog_bar_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumHeight(22)
        self.progress_label = QLabel()
        prog_bar_layout.addWidget(self.progress_bar, stretch=1)
        prog_bar_layout.addWidget(self.progress_label)
        progress_layout.addLayout(prog_bar_layout)

        self.summary_label = QLabel("")
        self.summary_label.setStyleSheet("font-size: 13px; color: #444;")
        progress_layout.addWidget(self.summary_label)

        layout.addLayout(progress_layout)

        # ── 압축 시작 버튼 ──
        self.btn_start = QPushButton()
        self.btn_start.setMinimumHeight(40)
        self.btn_start.setStyleSheet(
            """
            QPushButton {
                font-size: 15px;
                font-weight: bold;
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #93c5fd;
            }
            """
        )
        self.btn_start.clicked.connect(self._on_start)
        layout.addWidget(self.btn_start)

        # 모든 텍스트 적용
        self._retranslate_ui()

    # ────────── 다국어 ──────────

    def _on_language_changed(self, index: int):
        lang_code = self.lang_combo.itemData(index)
        set_language(lang_code)

        # 설정 저장
        settings = QSettings("PDFCompressor", "PDFCompressor")
        settings.setValue("language", lang_code)

        self._retranslate_ui()

    def _retranslate_ui(self):
        """현재 언어에 맞게 모든 UI 텍스트를 갱신"""
        self.setWindowTitle(tr("window_title"))

        # 버튼
        self.btn_add_files.setText(tr("btn_add_files"))
        self.btn_add_folder.setText(tr("btn_add_folder"))
        self.btn_clear.setText(tr("btn_clear"))

        # 시작/취소 버튼 (압축 중 여부에 따라)
        if self.worker and self.worker.isRunning():
            self.btn_start.setText(tr("btn_cancel"))
        else:
            self.btn_start.setText(tr("btn_start"))

        # 테이블 헤더
        self.table.setHorizontalHeaderLabels([
            tr("header_filename"),
            tr("header_original_size"),
            tr("header_compressed_size"),
            tr("header_status"),
        ])

        # 드래그앤드롭 힌트
        self.drop_hint.setText(tr("drop_hint"))

        # 프리셋 그룹
        self.preset_group.setTitle(tr("preset_group"))
        for btn in self.preset_buttons.buttons():
            key = btn.property("preset_key")
            label_key, desc_key, specs, _ = _PRESET_META[key]
            btn.setText(f"{key}\n{tr(label_key)}\n{specs}")
            btn.setToolTip(tr(desc_key))

        # 진행률 라벨
        self.progress_label.setText(
            tr("progress_files").format(done=0, total=len(self.file_list))
        )

    # ────────── 드래그앤드롭 ──────────

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        paths = []
        for url in urls:
            path = url.toLocalFile()
            if os.path.isfile(path) and path.lower().endswith(".pdf"):
                paths.append(path)
            elif os.path.isdir(path):
                paths.extend(self._scan_folder(path))
        self._add_files(paths)

    # ────────── 버튼 핸들러 ──────────

    def _on_add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, tr("dialog_select_pdf"), "", "PDF Files (*.pdf)"
        )
        if files:
            self._add_files(files)

    def _on_add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, tr("dialog_select_folder"))
        if folder:
            pdfs = self._scan_folder(folder)
            if pdfs:
                self._add_files(pdfs)
            else:
                QMessageBox.information(
                    self, tr("dialog_info"), tr("dialog_no_pdf")
                )

    def _on_clear(self):
        self.file_list.clear()
        self.table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.progress_label.setText(
            tr("progress_files").format(done=0, total=0)
        )
        self.summary_label.setText("")
        self.drop_hint.show()

    def _on_start(self):
        if not self.file_list:
            QMessageBox.warning(
                self, tr("dialog_info"), tr("dialog_add_files")
            )
            return

        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.btn_start.setText(tr("btn_start"))
            self._set_ui_enabled(True)
            return

        preset_idx = self.preset_buttons.checkedId()
        preset_key = PRESET_ORDER[preset_idx]

        # 상태 초기화
        for row in range(self.table.rowCount()):
            self.table.setItem(row, 2, QTableWidgetItem("-"))
            self.table.setItem(row, 3, QTableWidgetItem(tr("status_waiting")))

        self.progress_bar.setMaximum(len(self.file_list))
        self.progress_bar.setValue(0)
        self.progress_label.setText(
            tr("progress_files").format(done=0, total=len(self.file_list))
        )
        self.summary_label.setText("")

        self._set_ui_enabled(False)
        self.btn_start.setText(tr("btn_cancel"))
        self.btn_start.setEnabled(True)

        self.worker = CompressionWorker(list(self.file_list), preset_key)
        self.worker.progress.connect(self._on_progress)
        self.worker.file_done.connect(self._on_file_done)
        self.worker.file_error.connect(self._on_file_error)
        self.worker.all_done.connect(self._on_all_done)
        self.worker.start()

    # ────────── 워커 시그널 핸들러 ──────────

    def _on_progress(self, idx: int, msg: str):
        self.table.setItem(idx, 3, QTableWidgetItem(msg))
        self.progress_bar.setValue(idx)

    def _on_file_done(self, idx: int, original_size: int, compressed_size: int):
        self.table.setItem(idx, 2, QTableWidgetItem(format_size(compressed_size)))

        ratio = (1 - compressed_size / original_size) * 100 if original_size > 0 else 0
        status = tr("status_done").format(ratio=ratio)
        self.table.setItem(idx, 3, QTableWidgetItem(status))

        done_count = idx + 1
        self.progress_bar.setValue(done_count)
        self.progress_label.setText(
            tr("progress_files").format(done=done_count, total=len(self.file_list))
        )

        self._update_summary()

    def _on_file_error(self, idx: int, error_msg: str):
        status = tr("status_error").format(msg=error_msg[:30])
        self.table.setItem(idx, 3, QTableWidgetItem(status))

        done_count = idx + 1
        self.progress_bar.setValue(done_count)
        self.progress_label.setText(
            tr("progress_files").format(done=done_count, total=len(self.file_list))
        )

    def _on_all_done(self):
        self.btn_start.setText(tr("btn_start"))
        self._set_ui_enabled(True)
        self._update_summary()

    # ────────── 유틸 ──────────

    def _scan_folder(self, folder: str) -> list[str]:
        pdfs = []
        for f in Path(folder).rglob("*.pdf"):
            pdfs.append(str(f))
        return sorted(pdfs)

    def _add_files(self, paths: list[str]):
        existing = set(self.file_list)
        new_files = [p for p in paths if p not in existing]

        for filepath in new_files:
            self.file_list.append(filepath)
            row = self.table.rowCount()
            self.table.insertRow(row)

            name = Path(filepath).name
            size = os.path.getsize(filepath)

            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(format_size(size)))
            self.table.setItem(row, 2, QTableWidgetItem("-"))
            self.table.setItem(row, 3, QTableWidgetItem(tr("status_waiting")))

            self.table.item(row, 0).setToolTip(filepath)

        if self.file_list:
            self.drop_hint.hide()

    def _set_ui_enabled(self, enabled: bool):
        self.btn_add_files.setEnabled(enabled)
        self.btn_add_folder.setEnabled(enabled)
        self.btn_clear.setEnabled(enabled)
        self.lang_combo.setEnabled(enabled)
        for btn in self.preset_buttons.buttons():
            btn.setEnabled(enabled)

    def _update_summary(self):
        total_original = 0
        total_compressed = 0

        for row in range(self.table.rowCount()):
            idx = row
            if idx < len(self.file_list):
                filepath = self.file_list[idx]
                total_original += os.path.getsize(filepath)

            compressed_item = self.table.item(row, 2)
            if compressed_item and compressed_item.text() != "-":
                if idx < len(self.file_list):
                    compressed_path = (
                        Path(self.file_list[idx]).parent
                        / "compressed"
                        / Path(self.file_list[idx]).name
                    )
                    if compressed_path.exists():
                        total_compressed += os.path.getsize(compressed_path)

        if total_compressed > 0:
            ratio = (1 - total_compressed / total_original) * 100 if total_original > 0 else 0
            self.summary_label.setText(
                tr("progress_summary").format(
                    original=format_size(total_original),
                    compressed=format_size(total_compressed),
                    ratio=ratio,
                )
            )
