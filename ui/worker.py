from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal
import core.protocols as proto
from core.models import ConversionConfig, ConversionResult
from statuses import MISSING, Status


class BatchConversionWorker(QThread):
    progress_changed = pyqtSignal(int, int, str)
    conversion_finished = pyqtSignal(list, bool)
    error_occurred = pyqtSignal(str)

    def __init__(self,
                 files: list[Path],
                 output_dir: Path | Status,
                 config: ConversionConfig,
                 processor: proto.ImageProcessor) -> None:
        super().__init__()
        self._files = list(files)
        self._output_dir = output_dir
        self._config = config
        self._processor = processor
        self._is_cancelled = False

    def cancel(self) -> None:
        self._is_cancelled = True

    def run(self) -> None:
        results: list[ConversionResult] = []
        total = len(self._files)

        for index, source_path in enumerate(self._files, start=1):
            if self._is_cancelled:
                break

            self.progress_changed.emit(index - 1, total, source_path.name)
            target_dir = (
                source_path.parent / "output"
                if self._output_dir is MISSING
                else Path(self._output_dir)
            )

            try:
                result = self._processor.process(source_path, target_dir, self._config, index)
                results.append(result)
            except Exception as exc:
                self.error_occurred.emit(f"Ошибка при обработке {source_path.name}: {exc}")

            self.progress_changed.emit(index, total, source_path.name)

        self.conversion_finished.emit(results, self._is_cancelled)
