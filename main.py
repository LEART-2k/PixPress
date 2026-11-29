import sys
from PyQt6.QtWidgets import QApplication
from core import PillowImageProcessor, SettingsManager
from ui import MainWindow, ThemeManager


def main() -> None:
    app = QApplication(sys.argv)
    settings_manager = SettingsManager()
    theme_manager = ThemeManager(settings_manager.wallpapers_dir)
    processor = PillowImageProcessor()

    window = MainWindow(processor, settings_manager, theme_manager)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
