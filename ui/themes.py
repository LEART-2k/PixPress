import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QPainter, QPixmap
from PyQt6.QtWidgets import QWidget
from attrs import frozen
from core.settings import DEFAULT_THEME_ID, get_bundled_root
from statuses import MISSING, Status

WALLPAPER_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
STOCK_PREFIX = "stock:"


@frozen
class ThemeSpec:
    _theme_id: str
    _name: str
    _is_dark: bool
    _mesh_colors: tuple[tuple[int, int, int], ...]
    _panel_bg: str
    _input_bg: str
    _border_color: str
    _text_color: str
    _muted_text_color: str
    _accent_color: str
    _accent_hover: str
    _accent_text: str
    _button_bg: str
    _button_hover: str
    _border_radius: int

    @property
    def theme_id(self) -> str:
        return self._theme_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def is_dark(self) -> bool:
        return self._is_dark

    @property
    def mesh_colors(self) -> tuple[tuple[int, int, int], ...]:
        return self._mesh_colors

    @property
    def panel_bg(self) -> str:
        return self._panel_bg

    @property
    def input_bg(self) -> str:
        return self._input_bg

    @property
    def border_color(self) -> str:
        return self._border_color

    @property
    def text_color(self) -> str:
        return self._text_color

    @property
    def muted_text_color(self) -> str:
        return self._muted_text_color

    @property
    def accent_color(self) -> str:
        return self._accent_color

    @property
    def accent_hover(self) -> str:
        return self._accent_hover

    @property
    def accent_text(self) -> str:
        return self._accent_text

    @property
    def button_bg(self) -> str:
        return self._button_bg

    @property
    def button_hover(self) -> str:
        return self._button_hover

    @property
    def border_radius(self) -> int:
        return self._border_radius


THEMES: dict[str, ThemeSpec] = {
    "nordic": ThemeSpec(
        theme_id="nordic",
        name="Nordic Frost",
        is_dark=True,
        mesh_colors=(
            (36, 44, 58), (59, 82, 107), (46, 52, 64),
            (46, 62, 82), (76, 114, 140), (43, 54, 70),
            (32, 38, 48), (52, 74, 96), (38, 48, 62),
        ),
        panel_bg="rgba(34, 40, 50, 132)",
        input_bg="rgba(22, 26, 34, 138)",
        border_color="rgba(136, 192, 208, 145)",
        text_color="#ECEFF4",
        muted_text_color="#C8D4E4",
        accent_color="#88C0D0",
        accent_hover="#9FD2E0",
        accent_text="#1D232C",
        button_bg="rgba(54, 62, 78, 175)",
        button_hover="rgba(74, 86, 108, 215)",
        border_radius=8,
    ),
    "cyberpunk": ThemeSpec(
        theme_id="cyberpunk",
        name="Cyberpunk 2077",
        is_dark=True,
        mesh_colors=(
            (22, 10, 42), (78, 18, 92), (14, 58, 86),
            (46, 12, 68), (18, 22, 48), (0, 122, 148),
            (18, 8, 32), (96, 24, 78), (12, 38, 64),
        ),
        panel_bg="rgba(18, 12, 34, 132)",
        input_bg="rgba(12, 8, 24, 140)",
        border_color="rgba(0, 240, 255, 165)",
        text_color="#F4F6FF",
        muted_text_color="#B8C8E8",
        accent_color="#FCEE09",
        accent_hover="#FFF55A",
        accent_text="#120E1C",
        button_bg="rgba(40, 24, 68, 180)",
        button_hover="rgba(62, 38, 104, 220)",
        border_radius=3,
    ),
    "gta6": ThemeSpec(
        theme_id="gta6",
        name="Vice Sunset (GTA 6)",
        is_dark=True,
        mesh_colors=(
            (62, 22, 74), (178, 56, 116), (235, 122, 68),
            (48, 18, 64), (142, 42, 104), (214, 92, 84),
            (28, 14, 44), (86, 28, 82), (126, 48, 88),
        ),
        panel_bg="rgba(30, 14, 44, 132)",
        input_bg="rgba(20, 10, 32, 138)",
        border_color="rgba(255, 112, 166, 155)",
        text_color="#FFF3F8",
        muted_text_color="#ECC4DA",
        accent_color="#FF5E9C",
        accent_hover="#FF82B2",
        accent_text="#1E0E2A",
        button_bg="rgba(66, 30, 82, 180)",
        button_hover="rgba(92, 42, 112, 220)",
        border_radius=10,
    ),
    "furry": ThemeSpec(
        theme_id="furry",
        name="Furry Cozy",
        is_dark=True,
        mesh_colors=(
            (46, 56, 44), (138, 78, 38), (82, 96, 62),
            (38, 48, 38), (176, 98, 44), (62, 76, 52),
            (28, 36, 30), (112, 64, 34), (44, 54, 42),
        ),
        panel_bg="rgba(28, 34, 28, 130)",
        input_bg="rgba(20, 24, 20, 135)",
        border_color="rgba(232, 146, 76, 160)",
        text_color="#FAF2E8",
        muted_text_color="#E4D0BC",
        accent_color="#E6843E",
        accent_hover="#F29A58",
        accent_text="#211810",
        button_bg="rgba(54, 62, 50, 180)",
        button_hover="rgba(76, 86, 70, 220)",
        border_radius=12,
    ),
    "midnight": ThemeSpec(
        theme_id="midnight",
        name="Midnight Studio",
        is_dark=True,
        mesh_colors=(
            (24, 24, 30), (48, 52, 82), (28, 30, 38),
            (30, 32, 44), (66, 70, 118), (24, 26, 34),
            (18, 18, 24), (40, 44, 68), (22, 24, 30),
        ),
        panel_bg="rgba(24, 25, 32, 134)",
        input_bg="rgba(16, 17, 22, 140)",
        border_color="rgba(129, 140, 248, 140)",
        text_color="#F4F4F6",
        muted_text_color="#B8BACB",
        accent_color="#6366F1",
        accent_hover="#818CF8",
        accent_text="#FFFFFF",
        button_bg="rgba(42, 44, 56, 180)",
        button_hover="rgba(60, 63, 80, 220)",
        border_radius=8,
    ),
    "daylight": ThemeSpec(
        theme_id="daylight",
        name="Clean Daylight",
        is_dark=False,
        mesh_colors=(
            (226, 236, 246), (196, 220, 242), (236, 240, 246),
            (214, 228, 244), (182, 212, 238), (228, 234, 242),
            (234, 240, 248), (204, 224, 242), (224, 232, 242),
        ),
        panel_bg="rgba(255, 255, 255, 162)",
        input_bg="rgba(244, 247, 251, 175)",
        border_color="rgba(2, 132, 199, 135)",
        text_color="#141C26",
        muted_text_color="#3A485C",
        accent_color="#0284C7",
        accent_hover="#0369A1",
        accent_text="#FFFFFF",
        button_bg="rgba(232, 238, 246, 195)",
        button_hover="rgba(214, 226, 238, 230)",
        border_radius=8,
    ),
    "obsidian": ThemeSpec(
        theme_id="obsidian",
        name="Obsidian Mint",
        is_dark=True,
        mesh_colors=(
            (12, 16, 18), (20, 56, 46), (14, 20, 22),
            (16, 24, 24), (24, 78, 62), (12, 18, 20),
            (10, 12, 14), (18, 44, 38), (12, 16, 18),
        ),
        panel_bg="rgba(14, 18, 20, 136)",
        input_bg="rgba(10, 13, 15, 142)",
        border_color="rgba(16, 185, 129, 145)",
        text_color="#ECFDF5",
        muted_text_color="#B2C8C0",
        accent_color="#10B981",
        accent_hover="#34D399",
        accent_text="#091A14",
        button_bg="rgba(26, 34, 38, 185)",
        button_hover="rgba(38, 50, 56, 225)",
        border_radius=6,
    ),
}


class ThemeManager:
    def __init__(self, user_wallpapers_dir: Path) -> None:
        self._user_wallpapers_dir = user_wallpapers_dir
        self._bundled_wallpapers_dir = get_bundled_root() / "assets" / "themes"
        self._pixmap_cache: dict[tuple[str, str], QPixmap] = {}
        self._ensure_bundled_dir()

    @property
    def bundled_wallpapers_dir(self) -> Path:
        return self._bundled_wallpapers_dir

    def get_theme(self, theme_id: str) -> ThemeSpec:
        return THEMES.get(theme_id, THEMES[DEFAULT_THEME_ID])

    def invalidate_cache(self) -> None:
        self._pixmap_cache.clear()

    def list_stock_wallpapers(self) -> list[tuple[str, str]]:
        items: list[tuple[str, str]] = [
            (f"{STOCK_PREFIX}{tid}", f"Стоковые: {spec.name}")
            for tid, spec in THEMES.items()
        ]
        known_stems = set(THEMES.keys())

        if self._bundled_wallpapers_dir.exists():
            for file_path in sorted(self._bundled_wallpapers_dir.iterdir()):
                if (
                    file_path.is_file()
                    and file_path.suffix.lower() in WALLPAPER_EXTENSIONS
                    and file_path.stem not in known_stems
                ):
                    items.append((f"{STOCK_PREFIX}{file_path.stem}", f"Стоковые: {file_path.stem}"))
                    known_stems.add(file_path.stem)

        return items

    def get_wallpaper(self, theme_id: str, wallpaper_source: str | Status = MISSING) -> QPixmap:
        theme = self.get_theme(theme_id)
        source_key = wallpaper_source if isinstance(wallpaper_source, str) else "auto"
        cache_key = (theme.theme_id, source_key)

        cached = self._pixmap_cache.get(cache_key)
        if cached is not None and not cached.isNull():
            return cached

        wallpaper = self._resolve_wallpaper_pixmap(theme, wallpaper_source)
        self._pixmap_cache[cache_key] = wallpaper
        return wallpaper

    def _resolve_wallpaper_pixmap(self, theme: ThemeSpec, wallpaper_source: str | Status) -> QPixmap:
        if isinstance(wallpaper_source, str):
            if wallpaper_source.startswith(STOCK_PREFIX):
                stem = wallpaper_source[len(STOCK_PREFIX):]
                pixmap = self._load_named_wallpaper(stem)
                if not pixmap.isNull():
                    return pixmap
                if stem in THEMES:
                    return self._generate_gradient_wallpaper(THEMES[stem])
            else:
                custom_path = Path(wallpaper_source)
                if custom_path.is_file():
                    pixmap = QPixmap(str(custom_path))
                    if not pixmap.isNull():
                        return pixmap

        default_pixmap = self._load_named_wallpaper(theme.theme_id)
        if not default_pixmap.isNull():
            return default_pixmap

        return self._generate_gradient_wallpaper(theme)

    def _load_named_wallpaper(self, stem: str) -> QPixmap:
        for base_dir in (self._bundled_wallpapers_dir, self._user_wallpapers_dir):
            if not base_dir.exists():
                continue
            for ext in WALLPAPER_EXTENSIONS:
                candidate = base_dir / f"{stem}{ext}"
                if candidate.is_file():
                    pixmap = QPixmap(str(candidate))
                    if not pixmap.isNull():
                        return pixmap
        return QPixmap()

    def _ensure_bundled_dir(self) -> None:
        if getattr(sys, "frozen", False):
            return
        self._bundled_wallpapers_dir.mkdir(parents=True, exist_ok=True)
        readme_path = self._bundled_wallpapers_dir / "README.txt"
        if not readme_path.exists():
            readme_path.write_text(
                "Положите сюда стоковые обои (.jpg, .png, .webp) для вшивания в программу:\n"
                "  nordic.jpg    — Nordic Frost\n"
                "  cyberpunk.jpg — Cyberpunk 2077\n"
                "  gta6.jpg      — Vice Sunset (GTA 6)\n"
                "  furry.jpg     — Furry Cozy\n"
                "  midnight.jpg  — Midnight Studio\n"
                "  daylight.jpg  — Clean Daylight\n"
                "  obsidian.jpg  — Obsidian Mint\n\n"
                "Любые другие изображения в этой папке также появятся в списке выбора фона.\n",
                encoding="utf-8",
            )

    @staticmethod
    def _generate_gradient_wallpaper(theme: ThemeSpec) -> QPixmap:
        grid = Image.new("RGB", (3, 3))
        grid.putdata(list(theme.mesh_colors[:9]))
        smooth = grid.resize((1600, 900), Image.Resampling.BICUBIC)
        buffer = BytesIO()
        smooth.save(buffer, format="PNG")
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue())
        return pixmap

    @staticmethod
    def build_stylesheet(theme: ThemeSpec) -> str:
        r = theme.border_radius
        popup_bg = "rgba(22, 25, 32, 242)" if theme.is_dark else "rgba(248, 250, 253, 245)"
        return f"""
        QWidget {{
            color: {theme.text_color};
            font-size: 13px;
        }}
        QFrame#headerCard, QFrame#glassCard {{
            background-color: {theme.panel_bg};
            border: 1px solid {theme.border_color};
            border-radius: {r}px;
        }}
        QLabel#appTitle {{
            font-size: 20px;
            font-weight: 700;
            color: {theme.text_color};
            background: transparent;
        }}
        QLabel#versionBadge {{
            background-color: {theme.accent_color};
            color: {theme.accent_text};
            font-size: 11px;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: {max(3, r // 2)}px;
        }}
        QLabel#mutedLabel {{
            color: {theme.muted_text_color};
            background: transparent;
        }}
        QGroupBox {{
            background-color: {theme.panel_bg};
            border: 1px solid {theme.border_color};
            border-radius: {r}px;
            margin-top: 14px;
            padding: 12px 10px 10px 10px;
            font-weight: 600;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 12px;
            padding: 1px 8px;
            background-color: {popup_bg};
            border: 1px solid {theme.border_color};
            border-radius: {max(3, r // 2)}px;
            color: {theme.accent_color};
        }}
        QListWidget {{
            background-color: {theme.input_bg};
            border: 1px solid {theme.border_color};
            border-radius: {max(3, r - 2)}px;
            padding: 4px;
            outline: none;
        }}
        QListWidget::item {{
            padding: 5px 8px;
            border-radius: {max(2, r - 4)}px;
        }}
        QListWidget::item:selected {{
            background-color: {theme.accent_color};
            color: {theme.accent_text};
        }}
        QLineEdit, QSpinBox, QComboBox {{
            background-color: {theme.input_bg};
            border: 1px solid {theme.border_color};
            border-radius: {max(3, r - 2)}px;
            padding: 5px 8px;
            selection-background-color: {theme.accent_color};
            selection-color: {theme.accent_text};
        }}
        QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
            border: 1px solid {theme.accent_color};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 22px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {popup_bg};
            color: {theme.text_color};
            border: 1px solid {theme.border_color};
            selection-background-color: {theme.accent_color};
            selection-color: {theme.accent_text};
        }}
        QPushButton {{
            background-color: {theme.button_bg};
            border: 1px solid {theme.border_color};
            border-radius: {max(3, r - 1)}px;
            padding: 6px 14px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {theme.button_hover};
            border: 1px solid {theme.accent_color};
        }}
        QPushButton:disabled {{
            opacity: 0.5;
        }}
        QPushButton#primaryBtn {{
            background-color: {theme.accent_color};
            color: {theme.accent_text};
            border: none;
            font-weight: 700;
            padding: 7px 18px;
        }}
        QPushButton#primaryBtn:hover {{
            background-color: {theme.accent_hover};
        }}
        QCheckBox {{
            spacing: 8px;
            background: transparent;
        }}
        QCheckBox::indicator {{
            width: 16px;
            height: 16px;
            border-radius: 4px;
            border: 1px solid {theme.border_color};
            background-color: {theme.input_bg};
        }}
        QCheckBox::indicator:checked {{
            background-color: {theme.accent_color};
            border: 1px solid {theme.accent_color};
        }}
        QSlider::groove:horizontal {{
            height: 6px;
            background: {theme.input_bg};
            border: 1px solid {theme.border_color};
            border-radius: 3px;
        }}
        QSlider::sub-page:horizontal {{
            background: {theme.accent_color};
            border-radius: 3px;
        }}
        QSlider::handle:horizontal {{
            background: {theme.accent_color};
            border: 2px solid {theme.text_color};
            width: 14px;
            height: 14px;
            margin: -5px 0;
            border-radius: 8px;
        }}
        QProgressBar {{
            background-color: {theme.input_bg};
            border: 1px solid {theme.border_color};
            border-radius: {max(3, r - 2)}px;
            text-align: center;
            height: 18px;
            font-weight: 600;
        }}
        QProgressBar::chunk {{
            background-color: {theme.accent_color};
            border-radius: {max(2, r - 3)}px;
        }}
        """


def paint_themed_background(widget: QWidget,
                            painter: QPainter,
                            pixmap: QPixmap,
                            theme: ThemeSpec,
                            dim_percent: int) -> None:
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    target = widget.rect()

    if not pixmap.isNull():
        scaled = pixmap.scaled(
            target.size(),
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        src_x = max(0, (scaled.width() - target.width()) // 2)
        src_y = max(0, (scaled.height() - target.height()) // 2)
        source = QRect(src_x, src_y, target.width(), target.height())
        painter.drawPixmap(target, scaled, source)

    alpha = round(255 * max(0, min(90, dim_percent)) / 100)
    overlay_color = QColor(10, 12, 16, alpha) if theme.is_dark else QColor(245, 248, 252, alpha)
    painter.fillRect(target, overlay_color)
