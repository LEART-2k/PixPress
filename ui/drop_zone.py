from pathlib import Path
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent, QKeyEvent
from PyQt6.QtWidgets import QAbstractItemView, QListWidget
from core.processor import SUPPORTED_EXTENSIONS


class DropListWidget(QListWidget):
    files_dropped = pyqtSignal(list)
    remove_requested = pyqtSignal(list)

    def __init__(self) -> None:
        super().__init__()
        self.setAcceptDrops(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)

    def dragEnterEvent(self, event: QDragEnterEvent | None) -> None:
        if event is None or not event.mimeData().hasUrls():
            return
        event.acceptProposedAction()

    def dragMoveEvent(self, event: QDragMoveEvent | None) -> None:
        if event is None or not event.mimeData().hasUrls():
            return
        event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent | None) -> None:
        if event is None or not event.mimeData().hasUrls():
            return

        collected: list[Path] = []
        for url in event.mimeData().urls():
            local_path = Path(url.toLocalFile())
            self._collect_images(local_path, collected)

        if collected:
            self.files_dropped.emit(collected)

        event.acceptProposedAction()

    def keyPressEvent(self, event: QKeyEvent | None) -> None:
        if event is not None and event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            selected_paths = [Path(item.text()) for item in self.selectedItems()]
            if selected_paths:
                self.remove_requested.emit(selected_paths)
            return

        super().keyPressEvent(event)

    @staticmethod
    def _collect_images(target: Path, accumulator: list[Path]) -> None:
        if target.is_file():
            if target.suffix.lower() in SUPPORTED_EXTENSIONS:
                accumulator.append(target)
            return

        if not target.is_dir():
            return

        for file_path in sorted(target.rglob("*")):
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                accumulator.append(file_path)
