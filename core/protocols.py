from abc import ABC, abstractmethod
from pathlib import Path
from core.models import ConversionConfig, ConversionResult, PreviewResult


class ImageProcessor(ABC):
    @abstractmethod
    def process(self,
                source_path: Path,
                output_dir: Path,
                config: ConversionConfig,
                index: int = 1) -> ConversionResult:
        ...

    @abstractmethod
    def render_preview(self,
                       source_path: Path,
                       config: ConversionConfig) -> PreviewResult:
        ...
