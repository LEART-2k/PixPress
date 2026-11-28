from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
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
from core.models import ConversionConfig, DEFAULT_QUALITY, ImageFormat
from core.processor import SUPPORTED_EXTENSIONS
from statuses import MISSING, Status

APP_TITLE = "PixPress"
WINDOW_WIDTH = 880
WINDOW_HEIGHT = 560
MIN_QUALITY = 1
MAX_QUALITY = 100
DEFAULT_MAX_WIDTH = 1920


class MainWindow(QMainWindow):
    def __init__(self, processor: proto.ImageProcessor) -> None:
        super().__init__()
        self._processor = processor
        self._files: list[Path] = []
        self._output_dir: Path | Status = MISSING

        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self._setup_ui()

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
        group = QGroupBox("Очередь изображений")
        layout = QVBoxLayout(group)

        self._file_list = QListWidget()
        layout.addWidget(self._file_list)

        buttons_layout = QHBoxLayout()
        self._add_btn = QPushButton("Добавить файлы...")
        self._add_btn.clicked.connect(self._on_add_files)

        self._clear_btn = QPushButton("Очистить")
        self._clear_btn.clicked.connect(self._on_clear_files)

        buttons_layout.addWidget(self._add_btn)
        buttons_layout.addWidget(self._clear_btn)
        layout.addLayout(buttons_layout)

        return group

    def _create_right_panel(self) -> QGroupBox:
        group = QGroupBox("Параметры сжатия")
        layout = QFormLayout(group)

        self._format_combo = QComboBox()
        for fmt in ImageFormat:
            self._format_combo.addItem(fmt.value, fmt)
        layout.addRow("Формат:", self._format_combo)

        quality_layout = QHBoxLayout()
        self._quality_slider = QSlider(Qt.Orientation.Horizontal)
        self._quality_slider.setRange(MIN_QUALITY, MAX_QUALITY)
        self._quality_slider.setValue(DEFAULT_QUALITY)

        self._quality_label = QLabel(f"{DEFAULT_QUALITY}%")
        self._quality_label.setMinimumWidth(36)
        self._quality_slider.valueChanged.connect(
            lambda value: self._quality_label.setText(f"{value}%")
        )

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
        self._resize_check.toggled.connect(self._width_spin.setEnabled)

        width_layout.addWidget(self._resize_check)
        width_layout.addWidget(self._width_spin)
        layout.addRow(width_layout)

        self._exif_check = QCheckBox("Очистить EXIF-метаданные")
        self._exif_check.setChecked(True)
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
        self._status_label = QLabel("Готово к работе")
        self._convert_btn = QPushButton("Конвертировать")
        self._convert_btn.setMinimumHeight(36)
        self._convert_btn.clicked.connect(self._on_convert)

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

    def _on_add_files(self) -> None:
        extensions_mask = " ".join(f"*{ext}" for ext in sorted(SUPPORTED_EXTENSIONS))
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Выберите изображения",
            "",
            f"Изображения ({extensions_mask})",
        )
        if not paths:
            return

        for raw_path in paths:
            path = Path(raw_path)
            if path not in self._files:
                self._files.append(path)
                self._file_list.addItem(str(path))

        self._status_label.setText(f"Файлов в очереди: {len(self._files)}")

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

    def _on_convert(self) -> None:
        if not self._files:
            QMessageBox.warning(self, APP_TITLE, "Сначала добавьте хотя бы одно изображение.")
            return

        config = self._build_config()
        total = len(self._files)
        self._progress_bar.setMaximum(total)
        self._progress_bar.setValue(0)

        total_original = 0
        total_converted = 0

        for index, source_path in enumerate(self._files, start=1):
            target_dir = (
                source_path.parent / "output"
                if self._output_dir is MISSING
                else Path(self._output_dir)
            )
            result = self._processor.process(source_path, target_dir, config, index)
            total_original += result.original_size
            total_converted += result.converted_size
            self._progress_bar.setValue(index)

        saved_kb = (total_original - total_converted) / 1024
        ratio = (1 - total_converted / total_original) * 100 if total_original > 0 else 0.0
        self._status_label.setText(
            f"Готово! Обработано: {total} | Сэкономлено: {saved_kb:.1f} КБ ({ratio:.1f}%)"
        )
