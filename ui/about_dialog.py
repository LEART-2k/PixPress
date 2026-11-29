from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QPainter, QPaintEvent
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.settings import AppSettings
from ui.themes import ThemeManager, paint_themed_background

GITHUB_URL = "https://github.com/LEART-2k/PixPress"
APP_VERSION = "v1.0.0"


class AboutDialog(QDialog):
    def __init__(self,
                 settings: AppSettings,
                 theme_manager: ThemeManager,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._settings = settings
        self._theme_manager = theme_manager

        self.setWindowTitle("О программе — PixPress")
        self.setFixedSize(460, 340)

        theme = self._theme_manager.get_theme(settings.theme_id)
        self.setStyleSheet(self._theme_manager.build_stylesheet(theme))
        self._setup_ui()

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        theme = self._theme_manager.get_theme(self._settings.theme_id)
        wallpaper = self._theme_manager.get_wallpaper(self._settings.theme_id)
        paint_themed_background(self, painter, wallpaper, theme, self._settings.wallpaper_dim)

    def _setup_ui(self) -> None:
        root_layout = QVBoxLayout(self)

        card = QFrame()
        card.setObjectName("glassCard")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)
        card_layout.setContentsMargins(20, 20, 20, 20)

        title_row = QHBoxLayout()
        title_label = QLabel("PixPress")
        title_label.setObjectName("appTitle")
        version_badge = QLabel(APP_VERSION)
        version_badge.setObjectName("versionBadge")
        title_row.addWidget(title_label)
        title_row.addWidget(version_badge)
        title_row.addStretch(1)
        card_layout.addLayout(title_row)

        desc_label = QLabel(
            "Автономный десктопный конвертер и оптимизатор изображений "
            "с пакетной обработкой, интерактивным предпросмотром «До / После» "
            "и поддержкой форматов WebP, JPEG и PNG."
        )
        desc_label.setWordWrap(True)
        card_layout.addWidget(desc_label)

        stack_label = QLabel("Технологии: Python 3.10+ • PyQt6 • Pillow • attrs")
        stack_label.setObjectName("mutedLabel")
        card_layout.addWidget(stack_label)

        author_label = QLabel("Автор: LEART-2k  •  Лицензия: MIT")
        author_label.setObjectName("mutedLabel")
        card_layout.addWidget(author_label)

        card_layout.addStretch(1)

        buttons_row = QHBoxLayout()
        github_btn = QPushButton("GitHub проекта")
        github_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB_URL)))

        close_btn = QPushButton("Закрыть")
        close_btn.setObjectName("primaryBtn")
        close_btn.setAlignment(Qt.AlignmentFlag.AlignCenter) if hasattr(close_btn, "setAlignment") else None
        close_btn.clicked.connect(self.accept)

        buttons_row.addWidget(github_btn)
        buttons_row.addStretch(1)
        buttons_row.addWidget(close_btn)
        card_layout.addLayout(buttons_row)

        root_layout.addWidget(card)
