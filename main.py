import sys

from PyQt6.QtWidgets import QApplication

from core import PillowImageProcessor
from ui import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    processor = PillowImageProcessor()
    window = MainWindow(processor)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
