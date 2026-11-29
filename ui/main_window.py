from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QCloseEvent, QDesktopServices, QPainter, QPaintEvent
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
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
from core.models import ConversionConfig, ConversionResult, ImageFormat
from core.processor import SUPPORTED_EXTENSIONS
from core.settings import AppSettings, SettingsManager
from statuses import MISSING, Status
from ui.about_dialog import AboutDialog
from ui.drop_zone import DropListWidget
from ui.preview_dialog import PreviewDialog
from ui.settings_dialog import SettingsDialog
from ui.themes import THEMES, ThemeManager, paint_themed_background
from ui.worker import BatchConversionWorker

APP_TITLE = "PixPress"
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
MIN_QUALITY = 1
MAX_QUALITY = 100
DEFAULT_MAX_WIDTH = 1920


class MainWindow(QMainWindow):
    def __init__(self,
                 processor: proto.ImageProcessor,
                 settings_manager: SettingsManager,
                 theme_manager: ThemeManager) -> None:
        super().__init__()
        self._processor = processor
        self._settings_manager = settings_manager
        self._theme_manager = theme_manager
        self._settings = settings_manager.current

        self._active_theme_id = self._settings.theme_id
        self._active_wallpaper_source: str | Status = self._settings.wallpaper_source
        self._active_dim = self._settings.wallpaper_dim
        self._files: list[Path] = []
        self._output_dir: Path | Status = self._settings.output_dir
        self._worker: BatchConversionWorker | Status = MISSING
        self._preview_dialog: PreviewDialog | Status = MISSING

        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self._setup_ui()
        self._apply_settings_to_ui(self._settings)
        self._apply_appearance(
            self._active_theme_id,
            self._active_wallpaper_source,
            self._active_dim,
        )

        QTimer.singleShot(120, self._ensure_initial_output_dir)

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        theme = self._theme_manager.get_theme(self._active_theme_id)
        wallpaper = self._theme_manager.get_wallpaper(
            self._active_theme_id,
            self._active_wallpaper_source,
        )
        paint_themed_background(self, painter, wallpaper, theme, self._active_dim)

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
        root_layout.setSpacing(10)
        root_layout.addWidget(self._create_header_panel())

        panels_layout = QHBoxLayout()
        panels_layout.addWidget(self._create_left_panel(), stretch=3)
        panels_layout.addWidget(self._create_right_panel(), stretch=2)

        root_layout.addLayout(panels_layout, stretch=1)
        root_layout.addWidget(self._create_bottom_panel())

    def _create_header_panel(self) -> QFrame:
        header = QFrame()
        header.setObjectName("headerCard")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(14, 10, 14, 10)

        title_label = QLabel(APP_TITLE)
        title_label.setObjectName("appTitle")

        version_badge = QLabel("v1.0.0")
        version_badge.setObjectName("versionBadge")

        layout.addWidget(title_label)
        layout.addWidget(version_badge)
        layout.addStretch(1)

        theme_label = QLabel("Тема:")
        theme_label.setObjectName("mutedLabel")
        layout.addWidget(theme_label)

        self._theme_combo = QComboBox()
        self._theme_combo.setMinimumWidth(165)
        for theme_id, spec in THEMES.items():
            self._theme_combo.addItem(spec.name, theme_id)
        self._theme_combo.currentIndexChanged.connect(self._on_theme_selected)
        layout.addWidget(self._theme_combo)

        self._settings_btn = QPushButton("Настройки")
        self._settings_btn.clicked.connect(self._on_open_settings)
        layout.addWidget(self._settings_btn)

        self._about_btn = QPushButton("О программе")
        self._about_btn.clicked.connect(self._on_open_about)
        layout.addWidget(self._about_btn)

        return header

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
        self._quality_slider.setValue(self._settings.default_quality)

        self._quality_label = QLabel(f"{self._settings.default_quality}%")
        self._quality_label.setMinimumWidth(38)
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
        self._exif_check.setChecked(self._settings.strip_exif)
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
        self._output_label.setPlaceholderText("Выберите папку сохранения...")

        self._output_btn = QPushButton("Обзор...")
        self._output_btn.clicked.connect(self._on_select_output_dir)

        output_layout.addWidget(self._output_label)
        output_layout.addWidget(self._output_btn)
        layout.addRow("Сохранить в:", output_layout)

        return group

    def _create_bottom_panel(self) -> QFrame:
        bottom_card = QFrame()
        bottom_card.setObjectName("glassCard")
        layout = QVBoxLayout(bottom_card)
        layout.setContentsMargins(12, 10, 12, 10)

        self._progress_bar = QProgressBar()
        self._progress_bar.setValue(0)
        layout.addWidget(self._progress_bar)

        controls_layout = QHBoxLayout()
        self._status_label = QLabel("Готово к работе (перетащите файлы или дважды кликните для превью)")
        self._convert_btn = QPushButton("Конвертировать")
        self._convert_btn.setObjectName("primaryBtn")
        self._convert_btn.setMinimumHeight(36)
        self._convert_btn.clicked.connect(self._on_convert_clicked)

        controls_layout.addWidget(self._status_label, stretch=1)
        controls_layout.addWidget(self._convert_btn)
        layout.addLayout(controls_layout)

        return bottom_card

    def _ensure_initial_output_dir(self) -> None:
        if isinstance(self._output_dir, Path):
            self._output_dir.mkdir(parents=True, exist_ok=True)
            return

        QMessageBox.information(
            self,
            APP_TITLE,
            "Добро пожаловать в PixPress!\n\n"
            "Перед началом работы выберите папку, куда будут сохраняться готовые изображения. "
            "Выбор запомнится автоматически и его всегда можно будет изменить.",
        )

        selected_folder = QFileDialog.getExistingDirectory(
            self,
            "Выберите папку для сохранения готовых изображений",
            str(Path.home()),
        )

        if not selected_folder:
            QMessageBox.warning(
                self,
                APP_TITLE,
                "Для работы программы необходимо указать папку для сохранения изображений.",
            )
            selected_folder = QFileDialog.getExistingDirectory(
                self,
                "Выберите папку для сохранения готовых изображений",
                str(Path.home()),
            )

        chosen_path = (
            Path(selected_folder)
            if selected_folder
            else Path.home() / "PixPress_Output"
        )
        chosen_path.mkdir(parents=True, exist_ok=True)
        self._save_output_dir(chosen_path)

    def _save_output_dir(self, folder_path: Path) -> None:
        self._output_dir = folder_path
        self._output_label.setText(str(folder_path))
        updated = AppSettings(
            theme_id=self._settings.theme_id,
            wallpaper_source=self._settings.wallpaper_source,
            wallpaper_dim=self._settings.wallpaper_dim,
            output_dir=folder_path,
            default_format=self._settings.default_format,
            default_quality=self._settings.default_quality,
            strip_exif=self._settings.strip_exif,
            filename_suffix=self._settings.filename_suffix,
            open_folder_after=self._settings.open_folder_after,
            clear_queue_after=self._settings.clear_queue_after,
        )
        self._settings = updated
        self._settings_manager.save(updated)

    def _apply_settings_to_ui(self, settings: AppSettings) -> None:
        self._settings = settings
        theme_idx = self._theme_combo.findData(settings.theme_id)
        if theme_idx >= 0:
            self._theme_combo.blockSignals(True)
            self._theme_combo.setCurrentIndex(theme_idx)
            self._theme_combo.blockSignals(False)

        fmt_idx = self._format_combo.findData(settings.default_format)
        if fmt_idx >= 0:
            self._format_combo.setCurrentIndex(fmt_idx)

        self._quality_slider.setValue(settings.default_quality)
        self._quality_label.setText(f"{settings.default_quality}%")
        self._exif_check.setChecked(settings.strip_exif)

        if isinstance(settings.output_dir, Path):
            self._output_dir = settings.output_dir
            self._output_label.setText(str(settings.output_dir))

    def _apply_appearance(self,
                          theme_id: str,
                          wallpaper_source: str | Status,
                          wallpaper_dim: int) -> None:
        self._active_theme_id = theme_id
        self._active_wallpaper_source = wallpaper_source
        self._active_dim = wallpaper_dim
        theme = self._theme_manager.get_theme(theme_id)
        self.setStyleSheet(self._theme_manager.build_stylesheet(theme))
        self.update()

        if isinstance(self._preview_dialog, PreviewDialog) and self._preview_dialog.isVisible():
            self._preview_dialog.apply_appearance(theme_id, wallpaper_source, wallpaper_dim)

    def _on_theme_selected(self) -> None:
        theme_id = str(self._theme_combo.currentData())
        self._apply_appearance(theme_id, self._active_wallpaper_source, self._active_dim)
        updated = AppSettings(
            theme_id=theme_id,
            wallpaper_source=self._settings.wallpaper_source,
            wallpaper_dim=self._settings.wallpaper_dim,
            output_dir=self._settings.output_dir,
            default_format=self._settings.default_format,
            default_quality=self._settings.default_quality,
            strip_exif=self._settings.strip_exif,
            filename_suffix=self._settings.filename_suffix,
            open_folder_after=self._settings.open_folder_after,
            clear_queue_after=self._settings.clear_queue_after,
        )
        self._settings = updated
        self._settings_manager.save(updated)

    def _on_open_settings(self) -> None:
        dialog = SettingsDialog(self._settings_manager, self._theme_manager, self)
        dialog.live_appearance_changed.connect(self._apply_appearance)
        dialog.settings_saved.connect(self._on_settings_saved)
        dialog.exec()

    def _on_settings_saved(self, updated: AppSettings) -> None:
        self._apply_settings_to_ui(updated)
        self._apply_appearance(updated.theme_id, updated.wallpaper_source, updated.wallpaper_dim)
        self._notify_preview_config_changed()

    def _on_open_about(self) -> None:
        dialog = AboutDialog(self._settings, self._theme_manager, self)
        dialog.exec()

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
            filename_suffix=self._settings.filename_suffix,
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
            self._preview_dialog.apply_appearance(
                self._active_theme_id,
                self._active_wallpaper_source,
                self._active_dim,
            )
            self._preview_dialog.set_image(image_path, self._build_config())
            self._preview_dialog.show()
            self._preview_dialog.raise_()
            self._preview_dialog.activateWindow()
            return

        dialog = PreviewDialog(
            image_path=image_path,
            config=self._build_config(),
            processor=self._processor,
            theme_manager=self._theme_manager,
            theme_id=self._active_theme_id,
            wallpaper_source=self._active_wallpaper_source,
            wallpaper_dim=self._active_dim,
        )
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
        start_dir = (
            str(self._output_dir)
            if isinstance(self._output_dir, Path)
            else str(Path.home())
        )
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку для сохранения", start_dir)
        if not folder:
            return

        self._save_output_dir(Path(folder))

    def _on_convert_clicked(self) -> None:
        if isinstance(self._worker, BatchConversionWorker) and self._worker.isRunning():
            self._worker.cancel()
            self._convert_btn.setEnabled(False)
            self._status_label.setText("Отмена операции...")
            return

        if not self._files:
            QMessageBox.warning(self, APP_TITLE, "Сначала добавьте хотя бы одно изображение.")
            return

        if not isinstance(self._output_dir, Path):
            self._ensure_initial_output_dir()
            if not isinstance(self._output_dir, Path):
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

        if not was_cancelled and results:
            if self._settings.clear_queue_after:
                self._files.clear()
                self._file_list.clear()

            if self._settings.open_folder_after and isinstance(self._output_dir, Path):
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._output_dir)))

    def _on_worker_thread_finished(self) -> None:
        self._worker = MISSING

    def _set_controls_enabled(self, enabled: bool) -> None:
        self._theme_combo.setEnabled(enabled)
        self._settings_btn.setEnabled(enabled)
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
