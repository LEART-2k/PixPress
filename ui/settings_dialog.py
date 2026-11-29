from pathlib import Path

from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QPainter, QPaintEvent
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from core.models import DEFAULT_FILENAME_SUFFIX, DEFAULT_QUALITY, ImageFormat
from core.settings import AppSettings, DEFAULT_THEME_ID, DEFAULT_WALLPAPER_DIM, SettingsManager
from statuses import MISSING, Status
from ui.themes import THEMES, ThemeManager, paint_themed_background


class SettingsDialog(QDialog):
    settings_saved = pyqtSignal(object)
    live_appearance_changed = pyqtSignal(str, int)

    def __init__(self,
                 settings_manager: SettingsManager,
                 theme_manager: ThemeManager,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._settings_manager = settings_manager
        self._theme_manager = theme_manager
        self._initial_settings = settings_manager.current
        self._selected_output_dir: Path | Status = self._initial_settings.output_dir
        self._preview_theme_id = self._initial_settings.theme_id
        self._preview_dim = self._initial_settings.wallpaper_dim

        self.setWindowTitle("Настройки — PixPress")
        self.resize(540, 520)
        self._setup_ui()
        self._load_values(self._initial_settings)
        self._apply_theme()

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        theme = self._theme_manager.get_theme(self._preview_theme_id)
        wallpaper = self._theme_manager.get_wallpaper(self._preview_theme_id)
        paint_themed_background(self, painter, wallpaper, theme, self._preview_dim)

    def _setup_ui(self) -> None:
        root_layout = QVBoxLayout(self)

        appearance_group = QGroupBox("Оформление и фоновые обои")
        appearance_layout = QFormLayout(appearance_group)

        self._theme_combo = QComboBox()
        for theme_id, spec in THEMES.items():
            self._theme_combo.addItem(spec.name, theme_id)
        self._theme_combo.currentIndexChanged.connect(self._on_appearance_edited)
        appearance_layout.addRow("Тема оформления:", self._theme_combo)

        dim_layout = QHBoxLayout()
        self._dim_slider = QSlider(Qt.Orientation.Horizontal)
        self._dim_slider.setRange(0, 90)
        self._dim_slider.valueChanged.connect(self._on_appearance_edited)
        self._dim_label = QLabel("52%")
        self._dim_label.setMinimumWidth(38)
        dim_layout.addWidget(self._dim_slider)
        dim_layout.addWidget(self._dim_label)
        appearance_layout.addRow("Затемнение фона:", dim_layout)

        wallpaper_btns = QHBoxLayout()
        open_wallpapers_btn = QPushButton("Открыть папку с обоями")
        open_wallpapers_btn.clicked.connect(self._on_open_wallpapers_folder)
        reload_wallpapers_btn = QPushButton("Обновить обои")
        reload_wallpapers_btn.clicked.connect(self._on_reload_wallpapers)
        wallpaper_btns.addWidget(open_wallpapers_btn)
        wallpaper_btns.addWidget(reload_wallpapers_btn)
        appearance_layout.addRow(wallpaper_btns)

        root_layout.addWidget(appearance_group)

        defaults_group = QGroupBox("Параметры сохранения и сжатия")
        defaults_layout = QFormLayout(defaults_group)

        dir_layout = QHBoxLayout()
        self._output_dir_edit = QLineEdit()
        self._output_dir_edit.setReadOnly(True)
        browse_btn = QPushButton("Обзор...")
        browse_btn.clicked.connect(self._on_browse_output_dir)
        dir_layout.addWidget(self._output_dir_edit)
        dir_layout.addWidget(browse_btn)
        defaults_layout.addRow("Папка вывода:", dir_layout)

        self._format_combo = QComboBox()
        for fmt in ImageFormat:
            self._format_combo.addItem(fmt.value, fmt)
        defaults_layout.addRow("Формат по умолчанию:", self._format_combo)

        quality_layout = QHBoxLayout()
        self._quality_slider = QSlider(Qt.Orientation.Horizontal)
        self._quality_slider.setRange(1, 100)
        self._quality_label = QLabel("85%")
        self._quality_label.setMinimumWidth(38)
        self._quality_slider.valueChanged.connect(
            lambda val: self._quality_label.setText(f"{val}%")
        )
        quality_layout.addWidget(self._quality_slider)
        quality_layout.addWidget(self._quality_label)
        defaults_layout.addRow("Качество по умолчанию:", quality_layout)

        self._suffix_edit = QLineEdit()
        self._suffix_edit.setPlaceholderText("_pressed (пусто — без приписки)")
        defaults_layout.addRow("Суффикс к имени:", self._suffix_edit)

        self._exif_check = QCheckBox("Очищать EXIF-метаданные по умолчанию")
        defaults_layout.addRow(self._exif_check)

        root_layout.addWidget(defaults_group)

        behavior_group = QGroupBox("Действия после конвертации")
        behavior_layout = QVBoxLayout(behavior_group)
        self._open_after_check = QCheckBox("Открывать папку с результатами после завершения")
        self._clear_after_check = QCheckBox("Очищать очередь файлов после успешного завершения")
        behavior_layout.addWidget(self._open_after_check)
        behavior_layout.addWidget(self._clear_after_check)
        root_layout.addWidget(behavior_group)

        actions_layout = QHBoxLayout()
        reset_btn = QPushButton("Сбросить")
        reset_btn.clicked.connect(self._on_reset_defaults)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self._on_cancel)

        save_btn = QPushButton("Сохранить")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self._on_save)

        actions_layout.addWidget(reset_btn)
        actions_layout.addStretch(1)
        actions_layout.addWidget(cancel_btn)
        actions_layout.addWidget(save_btn)
        root_layout.addLayout(actions_layout)

    def _load_values(self, settings: AppSettings) -> None:
        theme_idx = self._theme_combo.findData(settings.theme_id)
        if theme_idx >= 0:
            self._theme_combo.blockSignals(True)
            self._theme_combo.setCurrentIndex(theme_idx)
            self._theme_combo.blockSignals(False)

        self._dim_slider.blockSignals(True)
        self._dim_slider.setValue(settings.wallpaper_dim)
        self._dim_slider.blockSignals(False)
        self._dim_label.setText(f"{settings.wallpaper_dim}%")

        self._selected_output_dir = settings.output_dir
        self._output_dir_edit.setText(
            str(settings.output_dir) if isinstance(settings.output_dir, Path) else ""
        )

        fmt_idx = self._format_combo.findData(settings.default_format)
        if fmt_idx >= 0:
            self._format_combo.setCurrentIndex(fmt_idx)

        self._quality_slider.setValue(settings.default_quality)
        self._quality_label.setText(f"{settings.default_quality}%")
        self._suffix_edit.setText(settings.filename_suffix)
        self._exif_check.setChecked(settings.strip_exif)
        self._open_after_check.setChecked(settings.open_folder_after)
        self._clear_after_check.setChecked(settings.clear_queue_after)

    def _apply_theme(self) -> None:
        theme = self._theme_manager.get_theme(self._preview_theme_id)
        self.setStyleSheet(self._theme_manager.build_stylesheet(theme))
        self.update()

    def _on_appearance_edited(self) -> None:
        self._preview_theme_id = str(self._theme_combo.currentData())
        self._preview_dim = self._dim_slider.value()
        self._dim_label.setText(f"{self._preview_dim}%")
        self._apply_theme()
        self.live_appearance_changed.emit(self._preview_theme_id, self._preview_dim)

    def _on_open_wallpapers_folder(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._settings_manager.wallpapers_dir)))

    def _on_reload_wallpapers(self) -> None:
        self._theme_manager.invalidate_cache()
        self.update()
        self.live_appearance_changed.emit(self._preview_theme_id, self._preview_dim)

    def _on_browse_output_dir(self) -> None:
        start_dir = (
            str(self._selected_output_dir)
            if isinstance(self._selected_output_dir, Path)
            else str(Path.home())
        )
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку для сохранения", start_dir)
        if not folder:
            return
        self._selected_output_dir = Path(folder)
        self._output_dir_edit.setText(folder)

    def _on_reset_defaults(self) -> None:
        defaults = AppSettings(
            theme_id=DEFAULT_THEME_ID,
            wallpaper_dim=DEFAULT_WALLPAPER_DIM,
            output_dir=self._selected_output_dir,
            default_format=ImageFormat.WEBP,
            default_quality=DEFAULT_QUALITY,
            strip_exif=True,
            filename_suffix=DEFAULT_FILENAME_SUFFIX,
            open_folder_after=False,
            clear_queue_after=False,
        )
        self._load_values(defaults)
        self._on_appearance_edited()

    def _on_cancel(self) -> None:
        self.live_appearance_changed.emit(
            self._initial_settings.theme_id,
            self._initial_settings.wallpaper_dim,
        )
        self.reject()

    def _on_save(self) -> None:
        updated = AppSettings(
            theme_id=self._preview_theme_id,
            wallpaper_dim=self._preview_dim,
            output_dir=self._selected_output_dir,
            default_format=self._format_combo.currentData(),
            default_quality=self._quality_slider.value(),
            strip_exif=self._exif_check.isChecked(),
            filename_suffix=self._suffix_edit.text().strip(),
            open_folder_after=self._open_after_check.isChecked(),
            clear_queue_after=self._clear_after_check.isChecked(),
        )
        self._settings_manager.save(updated)
        self.settings_saved.emit(updated)
        self.accept()
