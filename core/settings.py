import json
import os
import sys
from pathlib import Path
from attrs import frozen
from core.models import DEFAULT_FILENAME_SUFFIX, DEFAULT_QUALITY, ImageFormat
from statuses import MISSING, Status

APP_DIR_NAME = "PixPress"
SETTINGS_FILENAME = "settings.json"
WALLPAPERS_DIR_NAME = "wallpapers"
DEFAULT_THEME_ID = "nordic"
DEFAULT_WALLPAPER_DIM = 52


def get_app_data_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    app_dir = base / APP_DIR_NAME
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_bundled_root() -> Path:
    meipass = getattr(sys, "_MEIPASS", MISSING)
    if isinstance(meipass, str):
        return Path(meipass)
    return Path(__file__).resolve().parent.parent


@frozen
class AppSettings:
    _theme_id: str = DEFAULT_THEME_ID
    _wallpaper_dim: int = DEFAULT_WALLPAPER_DIM
    _output_dir: Path | Status = MISSING
    _default_format: ImageFormat = ImageFormat.WEBP
    _default_quality: int = DEFAULT_QUALITY
    _strip_exif: bool = True
    _filename_suffix: str = DEFAULT_FILENAME_SUFFIX
    _open_folder_after: bool = False
    _clear_queue_after: bool = False

    @property
    def theme_id(self) -> str:
        return self._theme_id

    @property
    def wallpaper_dim(self) -> int:
        return self._wallpaper_dim

    @property
    def output_dir(self) -> Path | Status:
        return self._output_dir

    @property
    def default_format(self) -> ImageFormat:
        return self._default_format

    @property
    def default_quality(self) -> int:
        return self._default_quality

    @property
    def strip_exif(self) -> bool:
        return self._strip_exif

    @property
    def filename_suffix(self) -> str:
        return self._filename_suffix

    @property
    def open_folder_after(self) -> bool:
        return self._open_folder_after

    @property
    def clear_queue_after(self) -> bool:
        return self._clear_queue_after


class SettingsManager:
    def __init__(self) -> None:
        self._app_dir = get_app_data_dir()
        self._settings_path = self._app_dir / SETTINGS_FILENAME
        self._wallpapers_dir = self._app_dir / WALLPAPERS_DIR_NAME
        self._ensure_wallpapers_dir()
        self._current = self._load_from_disk()

    @property
    def current(self) -> AppSettings:
        return self._current

    @property
    def wallpapers_dir(self) -> Path:
        return self._wallpapers_dir

    def save(self, settings: AppSettings) -> None:
        self._current = settings
        raw_output = str(settings.output_dir) if isinstance(settings.output_dir, Path) else ""
        payload = {
            "theme_id": settings.theme_id,
            "wallpaper_dim": settings.wallpaper_dim,
            "output_dir": raw_output,
            "default_format": settings.default_format.value,
            "default_quality": settings.default_quality,
            "strip_exif": settings.strip_exif,
            "filename_suffix": settings.filename_suffix,
            "open_folder_after": settings.open_folder_after,
            "clear_queue_after": settings.clear_queue_after,
        }
        self._settings_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _ensure_wallpapers_dir(self) -> None:
        self._wallpapers_dir.mkdir(parents=True, exist_ok=True)
        guide_file = self._wallpapers_dir / "README.txt"
        if not guide_file.exists():
            guide_file.write_text(
                "Положите сюда свои фоновые изображения (.jpg, .png, .webp) с именами тем:\n"
                "  nordic.jpg    — Nordic Frost\n"
                "  cyberpunk.jpg — Cyberpunk 2077\n"
                "  gta6.jpg      — Vice Sunset (GTA 6)\n"
                "  furry.jpg     — Furry Cozy\n"
                "  midnight.jpg  — Midnight Studio\n"
                "  daylight.jpg  — Clean Daylight\n"
                "  obsidian.jpg  — Obsidian Mint\n",
                encoding="utf-8",
            )

    def _load_from_disk(self) -> AppSettings:
        if not self._settings_path.exists():
            return AppSettings()

        try:
            data = json.loads(self._settings_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return AppSettings()

        raw_output = str(data.get("output_dir", "")).strip()
        output_dir: Path | Status = Path(raw_output) if raw_output else MISSING

        raw_format = str(data.get("default_format", ImageFormat.WEBP.value))
        try:
            default_format = ImageFormat(raw_format)
        except ValueError:
            default_format = ImageFormat.WEBP

        raw_quality = int(data.get("default_quality", DEFAULT_QUALITY))
        quality = max(1, min(100, raw_quality))

        raw_dim = int(data.get("wallpaper_dim", DEFAULT_WALLPAPER_DIM))
        wallpaper_dim = max(0, min(90, raw_dim))

        return AppSettings(
            theme_id=str(data.get("theme_id", DEFAULT_THEME_ID)),
            wallpaper_dim=wallpaper_dim,
            output_dir=output_dir,
            default_format=default_format,
            default_quality=quality,
            strip_exif=bool(data.get("strip_exif", True)),
            filename_suffix=str(data.get("filename_suffix", DEFAULT_FILENAME_SUFFIX)),
            open_folder_after=bool(data.get("open_folder_after", False)),
            clear_queue_after=bool(data.get("clear_queue_after", False)),
        )
