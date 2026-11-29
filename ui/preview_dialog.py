from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QPaintEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

import core.protocols as proto
from core.models import ConversionConfig, ImageFormat
from statuses import Status
from ui.split_preview import SplitImageWidget
from ui.themes import ThemeManager, paint_themed_background

PREVIEW_MIN_WIDTH = 840
PREVIEW_MIN_HEIGHT = 620
DEBOUNCE_MS = 120


class PreviewDialog(QDialog):
    config_changed = pyqtSignal(object)

    def __init__(self,
                 image_path: Path,
                 config: ConversionConfig,
                 processor: proto.ImageProcessor,
                 theme_manager: ThemeManager,
                 theme_id: str,
                 wallpaper_source: str | Status,
                 wallpaper_dim: int,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._image_path = image_path
        self._config = config
        self._processor = processor
        self._theme_manager = theme_manager
        self._theme_id = theme_id
        self._wallpaper_source: str | Status = wallpaper_source
        self._wallpaper_dim = wallpaper_dim
        self._is_syncing = False

        self.setWindowTitle(f"Предпросмотр — {image_path.name}")
        self.resize(PREVIEW_MIN_WIDTH, PREVIEW_MIN_HEIGHT)

        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(DEBOUNCE_MS)
        self._render_timer.timeout.connect(self._render_preview)

        self._setup_ui()
        self.apply_appearance(theme_id, wallpaper_source, wallpaper_dim)
        self._apply_config_to_controls(config)
        self._render_preview()

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        theme = self._theme_manager.get_theme(self._theme_id)
        wallpaper = self._theme_manager.get_wallpaper(self._theme_id, self._wallpaper_source)
        paint_themed_background(self, painter, wallpaper, theme, self._wallpaper_dim)

    def apply_appearance(self,
                         theme_id: str,
                         wallpaper_source: str | Status,
                         wallpaper_dim: int) -> None:
        self._theme_id = theme_id
        self._wallpaper_source = wallpaper_source
        self._wallpaper_dim = wallpaper_dim
        theme = self._theme_manager.get_theme(theme_id)
        self.setStyleSheet(self._theme_manager.build_stylesheet(theme))
        self.update()

    def set_image(self, image_path: Path, config: ConversionConfig) -> None:
        self._image_path = image_path
        self._config = config
        self.setWindowTitle(f"Предпросмотр — {image_path.name}")
        self._apply_config_to_controls(config)
        self._render_preview()

    def update_config(self, config: ConversionConfig) -> None:
        self._config = config
        self._apply_config_to_controls(config)
        self._render_timer.start()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        self._split_widget = SplitImageWidget()
        layout.addWidget(self._split_widget, stretch=1)

        bottom_card = QFrame()
        bottom_card.setObjectName("glassCard")
        bottom_layout = QVBoxLayout(bottom_card)

        self._stats_label = QLabel("Расчёт параметров...")
        self._stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom_layout.addWidget(self._stats_label)

        controls_layout = QHBoxLayout()

        controls_layout.addWidget(QLabel("Формат:"))
        self._format_combo = QComboBox()
        for fmt in ImageFormat:
            self._format_combo.addItem(fmt.value, fmt)
        self._format_combo.currentIndexChanged.connect(self._on_controls_edited)
        controls_layout.addWidget(self._format_combo)

        controls_layout.addWidget(QLabel("Качество:"))
        self._quality_slider = QSlider(Qt.Orientation.Horizontal)
        self._quality_slider.setRange(1, 100)
        self._quality_slider.valueChanged.connect(self._on_controls_edited)
        controls_layout.addWidget(self._quality_slider, stretch=1)

        self._quality_value_label = QLabel("85%")
        self._quality_value_label.setMinimumWidth(40)
        controls_layout.addWidget(self._quality_value_label)

        close_btn = QPushButton("Закрыть")
        close_btn.setObjectName("primaryBtn")
        close_btn.clicked.connect(self.close)
        controls_layout.addWidget(close_btn)

        bottom_layout.addLayout(controls_layout)
        layout.addWidget(bottom_card)

    def _apply_config_to_controls(self, config: ConversionConfig) -> None:
        self._is_syncing = True
        try:
            index = self._format_combo.findData(config.target_format)
            if index >= 0:
                self._format_combo.setCurrentIndex(index)
            self._quality_slider.setValue(config.quality)
            self._quality_value_label.setText(f"{config.quality}%")
        finally:
            self._is_syncing = False

    def _on_controls_edited(self) -> None:
        quality = self._quality_slider.value()
        self._quality_value_label.setText(f"{quality}%")

        if self._is_syncing:
            return

        target_format: ImageFormat = self._format_combo.currentData()
        self._config = ConversionConfig(
            target_format=target_format,
            quality=quality,
            max_width=self._config.max_width,
            strip_exif=self._config.strip_exif,
            rename_pattern=self._config.rename_pattern,
            filename_suffix=self._config.filename_suffix,
        )
        self.config_changed.emit(self._config)
        self._render_timer.start()

    def _render_preview(self) -> None:
        try:
            result = self._processor.render_preview(self._image_path, self._config)
        except Exception as exc:
            QMessageBox.warning(self, "Ошибка предпросмотра", str(exc))
            return

        self._split_widget.set_images(result.original_preview_bytes, result.converted_bytes)

        orig_kb = result.original_size / 1024
        conv_kb = result.converted_size / 1024
        saved_kb = result.saved_bytes / 1024
        orig_w, orig_h = result.original_dimensions
        conv_w, conv_h = result.converted_dimensions

        self._stats_label.setText(
            f"До: {orig_kb:.1f} КБ ({orig_w}×{orig_h})   →   "
            f"После: {conv_kb:.1f} КБ ({conv_w}×{conv_h})   |   "
            f"Экономия: {saved_kb:.1f} КБ ({result.compression_ratio:.1f}%)"
        )
