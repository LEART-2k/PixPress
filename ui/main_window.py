from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

import core.protocols as proto
from core.models import ConversionConfig, ConversionResult, DEFAULT_QUALITY, ImageFormat
from core.processor import SUPPORTED_EXTENSIONS
from statuses import MISSING, Status
from ui.drop_zone import DropListWidget
from ui.preview_dialog import PreviewDialog
from ui.worker import BatchConversionWorker

APP_TITLE = "PixPress"
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 580
MIN_QUALITY = 1
MAX_QUALITY = 100
DEFAULT_MAX_WIDTH = 1920


class MainWindow(QMainWindow):
    def __init__(self, processor: proto.ImageProcessor) -> None:
        super().__init__()
        self._processor = processor
        self._files: list[Path] = []
        self._output_dir: Path | Status = MISSING
        self._worker: BatchConversionWorker | Status = MISSING
        self._preview_dialog: PreviewDialog | Status = MISSING

        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self._setup_ui()

    def closeEvent(self, event: QCloseEvent | None) -> None:
        if isinstance(self._preview_dialog, PreviewDialog):
            self._preview_dialog.close()

        if isinstance(self._worker, BatchConversionWorker) and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait()
        super().closeEvent(event)

    def _setup_ui(self) -> None:
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        panels_layout = QHBoxLayout()
        panels_layout.addWidget(self._create_left_panel(), stretch=3)
        panels_layout.addWidget(self._create_right_panel(), stretch=2)

        root_layout.addLayout(panels_layout)
        root_layout.addLayout(self._create_bottom_panel())

    def _create_left_panel(self) -> QGroupBox:
        group = QGroupBox("Очередь изображений (перетащите файлы или двойной клик для превью)")
        layout = QVBoxLayout(group)

        self._file_list = DropListWidget()
        self._file_list.files_dropped.connect(self._append_files)
        self._file_list.remove_requested.connect(self._remove_files)
        self._file_list.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self._file_list)

        buttons_layout = QHBoxLayout()
        self._add_btn = QPushButton("Добавить файлы...")
        self._add_btn.clicked.connect(self._on_add_files)

        self._preview_btn = QPushButton("Предпросмотр")
        self._preview_btn.clicked.connect(self._on_open_preview)

        self._clear_btn = QPushButton("Очистить")
        self._clear_btn.clicked.connect(self._on_clear_files)

        buttons_layout.addWidget(self._add_btn)
        buttons_layout.addWidget(self._preview_btn)
        buttons_layout.addWidget(self._clear_btn)
        layout.addLayout(buttons_layout)

        return group

    def _create_right_panel(self) -> QGroupBox:
        group = QGroupBox("Параметры сжатия")
        layout = QFormLayout(group)

        self._format_combo = QComboBox()
        for fmt in ImageFormat:
            self._format_combo.addItem(fmt.value, fmt)
        self._format_combo.currentIndexChanged.connect(self._notify_preview_config_changed)
        layout.addRow("Формат:", self._format_combo)

        quality_layout = QHBoxLayout()
        self._quality_slider = QSlider(Qt.Orientation.Horizontal)
        self._quality_slider.setRange(MIN_QUALITY, MAX_QUALITY)
        self._quality_slider.setValue(DEFAULT_QUALITY)

        self._quality_label = QLabel(f"{DEFAULT_QUALITY}%")
        self._quality_label.setMinimumWidth(36)
        self._quality_slider.valueChanged.connect(self._on_quality_slider_changed)

        quality_layout.addWidget(self._quality_slider)
        quality_layout.addWidget(self._quality_label)
        layout.addRow("Качество:", quality_layout)

        width_layout = QHBoxLayout()
        self._resize_check = QCheckBox("Макс. ширина:")
        self._width_spin = QSpinBox()
        self._width_spin.setRange(64, 16000)
        self._width_spin.setValue(DEFAULT_MAX_WIDTH)
        self._width_spin.setSuffix(" px")
        self._width_spin.setEnabled(False)
        self._resize_check.toggled.connect(self._on_resize_toggled)
        self._width_spin.valueChanged.connect(self._notify_preview_config_changed)

        width_layout.addWidget(self._resize_check)
        width_layout.addWidget(self._width_spin)
        layout.addRow(width_layout)

        self._exif_check = QCheckBox("Очистить EXIF-метаданные")
        self._exif_check.setChecked(True)
        self._exif_check.toggled.connect(self._notify_preview_config_changed)
        layout.addRow(self._exif_check)

        self._rename_check = QCheckBox("Переименовать по шаблону:")
        self._rename_edit = QLineEdit()
        self._rename_edit.setPlaceholderText("photo_{num}")
        self._rename_edit.setEnabled(False)
        self._rename_check.toggled.connect(self._rename_edit.setEnabled)
        layout.addRow(self._rename_check)
        layout.addRow(self._rename_edit)

        output_layout = QHBoxLayout()
        self._output_label = QLineEdit()
        self._output_label.setReadOnly(True)
        self._output_label.setPlaceholderText("Папка output рядом с файлами")

        self._output_btn = QPushButton("Обзор...")
        self._output_btn.clicked.connect(self._on_select_output_dir)

        output_layout.addWidget(self._output_label)
        output_layout.addWidget(self._output_btn)
        layout.addRow("Сохранить в:", output_layout)

        return group

    def _create_bottom_panel(self) -> QVBoxLayout:
        layout = QVBoxLayout()

        self._progress_bar = QProgressBar()
        self._progress_bar.setValue(0)
        layout.addWidget(self._progress_bar)

        controls_layout = QHBoxLayout()
        self._status_label = QLabel("Готово к работе (перетащите файлы или дважды кликните для превью)")
        self._convert_btn = QPushButton("Конвертировать")
        self._convert_btn.setMinimumHeight(36)
        self._convert_btn.clicked.connect(self._on_convert_clicked)

        controls_layout.addWidget(self._status_label, stretch=1)
        controls_layout.addWidget(self._convert_btn)
        layout.addLayout(controls_layout)

        return layout

    def _build_config(self) -> ConversionConfig:
        target_format: ImageFormat = self._format_combo.currentData()
        max_width: int | Status = (
            self._width_spin.value() if self._resize_check.isChecked() else MISSING
        )
        rename_pattern: str | Status = (
            self._rename_edit.text() if self._rename_check.isChecked() else MISSING
        )
        return ConversionConfig(
            target_format=target_format,
            quality=self._quality_slider.value(),
            max_width=max_width,
            strip_exif=self._exif_check.isChecked(),
            rename_pattern=rename_pattern,
        )

    def _on_quality_slider_changed(self, value: int) -> None:
        self._quality_label.setText(f"{value}%")
        self._notify_preview_config_changed()

    def _on_resize_toggled(self, checked: bool) -> None:
        self._width_spin.setEnabled(checked)
        self._notify_preview_config_changed()

    def _notify_preview_config_changed(self) -> None:
        if isinstance(self._preview_dialog, PreviewDialog) and self._preview_dialog.isVisible():
            self._preview_dialog.update_config(self._build_config())

    def _on_preview_config_changed(self, config: ConversionConfig) -> None:
        index = self._format_combo.findData(config.target_format)
        if index >= 0:
            self._format_combo.blockSignals(True)
            self._format_combo.setCurrentIndex(index)
            self._format_combo.blockSignals(False)

        self._quality_slider.blockSignals(True)
        self._quality_slider.setValue(config.quality)
        self._quality_slider.blockSignals(False)
        self._quality_label.setText(f"{config.quality}%")

    def _on_item_double_clicked(self, item: QListWidgetItem) -> None:
        self._open_preview_for(Path(item.text()))

    def _on_open_preview(self) -> None:
        if not self._files:
            QMessageBox.information(self, APP_TITLE, "Добавьте изображение в очередь для предпросмотра.")
            return

        selected = self._file_list.currentItem()
        target_path = Path(selected.text()) if selected is not None else self._files[0]
        self._open_preview_for(target_path)

    def _open_preview_for(self, image_path: Path) -> None:
        if not image_path.exists():
            QMessageBox.warning(self, APP_TITLE, f"Файл не найден: {image_path}")
            return

        if isinstance(self._preview_dialog, PreviewDialog):
            self._preview_dialog.set_image(image_path, self._build_config())
            self._preview_dialog.show()
            self._preview_dialog.raise_()
            self._preview_dialog.activateWindow()
            return

        dialog = PreviewDialog(image_path, self._build_config(), self._processor)
        dialog.config_changed.connect(self._on_preview_config_changed)
        dialog.finished.connect(self._on_preview_closed)
        self._preview_dialog = dialog
        dialog.show()

    def _on_preview_closed(self) -> None:
        self._preview_dialog = MISSING

    def _append_files(self, paths: list[Path]) -> None:
        added_count = 0
        for path in paths:
            if path not in self._files:
                self._files.append(path)
                self._file_list.addItem(str(path))
                added_count += 1

        if added_count > 0:
            self._status_label.setText(f"Файлов в очереди: {len(self._files)}")

    def _remove_files(self, paths_to_remove: list[Path]) -> None:
        remove_set = set(paths_to_remove)
        self._files = [path for path in self._files if path not in remove_set]
        self._file_list.clear()
        for path in self._files:
            self._file_list.addItem(str(path))

        self._status_label.setText(f"Файлов в очереди: {len(self._files)}")

    def _on_add_files(self) -> None:
        extensions_mask = " ".join(f"*{ext}" for ext in sorted(SUPPORTED_EXTENSIONS))
        raw_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Выберите изображения",
            "",
            f"Изображения ({extensions_mask})",
        )
        if not raw_paths:
            return

        self._append_files([Path(p) for p in raw_paths])

    def _on_clear_files(self) -> None:
        self._files.clear()
        self._file_list.clear()
        self._progress_bar.setValue(0)
        self._status_label.setText("Очередь очищена")

    def _on_select_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку для сохранения")
        if not folder:
            return

        self._output_dir = Path(folder)
        self._output_label.setText(str(self._output_dir))

    def _on_convert_clicked(self) -> None:
        if isinstance(self._worker, BatchConversionWorker) and self._worker.isRunning():
            self._worker.cancel()
            self._convert_btn.setEnabled(False)
            self._status_label.setText("Отмена операции...")
            return

        if not self._files:
            QMessageBox.warning(self, APP_TITLE, "Сначала добавьте хотя бы одно изображение.")
            return

        self._set_controls_enabled(False)
        self._convert_btn.setText("Отмена")
        self._progress_bar.setMaximum(len(self._files))
        self._progress_bar.setValue(0)

        worker = BatchConversionWorker(
            files=self._files,
            output_dir=self._output_dir,
            config=self._build_config(),
            processor=self._processor,
        )
        worker.progress_changed.connect(self._on_progress_changed)
        worker.conversion_finished.connect(self._on_conversion_finished)
        worker.error_occurred.connect(self._on_worker_error)
        worker.finished.connect(self._on_worker_thread_finished)
        worker.finished.connect(worker.deleteLater)
        self._worker = worker
        worker.start()

    def _on_progress_changed(self, current: int, total: int, filename: str) -> None:
        self._progress_bar.setValue(current)
        self._status_label.setText(f"Обработка ({current}/{total}): {filename}")

    def _on_worker_error(self, message: str) -> None:
        QMessageBox.warning(self, APP_TITLE, message)

    def _on_conversion_finished(self, results: list[ConversionResult], was_cancelled: bool) -> None:
        self._set_controls_enabled(True)
        self._convert_btn.setEnabled(True)
        self._convert_btn.setText("Конвертировать")

        total_original = sum(r.original_size for r in results)
        total_converted = sum(r.converted_size for r in results)
        saved_kb = (total_original - total_converted) / 1024
        ratio = (1 - total_converted / total_original) * 100 if total_original > 0 else 0.0

        prefix = "Остановлено." if was_cancelled else "Готово!"
        self._status_label.setText(
            f"{prefix} Обработано: {len(results)} | Сэкономлено: {saved_kb:.1f} КБ ({ratio:.1f}%)"
        )

    def _on_worker_thread_finished(self) -> None:
        self._worker = MISSING

    def _set_controls_enabled(self, enabled: bool) -> None:
        self._add_btn.setEnabled(enabled)
        self._preview_btn.setEnabled(enabled)
        self._clear_btn.setEnabled(enabled)
        self._format_combo.setEnabled(enabled)
        self._quality_slider.setEnabled(enabled)
        self._resize_check.setEnabled(enabled)
        self._width_spin.setEnabled(enabled and self._resize_check.isChecked())
        self._exif_check.setEnabled(enabled)
        self._rename_check.setEnabled(enabled)
        self._rename_edit.setEnabled(enabled and self._rename_check.isChecked())
        self._output_btn.setEnabled(enabled)
