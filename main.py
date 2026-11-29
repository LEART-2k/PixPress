import sys
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication
from core import PillowImageProcessor, SettingsManager, get_bundled_root
from ui import MainWindow, ThemeManager


def main() -> None:
    app = QApplication(sys.argv)

    icon_path = get_bundled_root() / "assets" / "icon.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))

    settings_manager = SettingsManager()
    theme_manager = ThemeManager(settings_manager.wallpapers_dir)
    processor = PillowImageProcessor()

    window = MainWindow(processor, settings_manager, theme_manager)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
