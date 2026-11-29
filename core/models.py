from enum import Enum
from pathlib import Path
from attrs import frozen
from statuses import Status, MISSING

DEFAULT_QUALITY = 85
DEFAULT_FILENAME_SUFFIX = "_pressed"


class ImageFormat(Enum):
    WEBP = "WEBP"
    JPEG = "JPEG"
    PNG = "PNG"

    @property
    def extension(self) -> str:
        extensions = {
            ImageFormat.WEBP: ".webp",
            ImageFormat.JPEG: ".jpg",
            ImageFormat.PNG: ".png",
        }
        return extensions[self]


@frozen
class ConversionConfig:
    _target_format: ImageFormat = ImageFormat.WEBP
    _quality: int = DEFAULT_QUALITY
    _max_width: int | Status = MISSING
    _strip_exif: bool = True
    _rename_pattern: str | Status = MISSING
    _filename_suffix: str = DEFAULT_FILENAME_SUFFIX

    @property
    def target_format(self) -> ImageFormat:
        return self._target_format

    @property
    def quality(self) -> int:
        return self._quality

    @property
    def max_width(self) -> int | Status:
        return self._max_width

    @property
    def strip_exif(self) -> bool:
        return self._strip_exif

    @property
    def rename_pattern(self) -> str | Status:
        return self._rename_pattern

    @property
    def filename_suffix(self) -> str:
        return self._filename_suffix


@frozen
class ConversionResult:
    _source_path: Path
    _output_path: Path
    _original_size: int
    _converted_size: int

    @property
    def source_path(self) -> Path:
        return self._source_path

    @property
    def output_path(self) -> Path:
        return self._output_path

    @property
    def original_size(self) -> int:
        return self._original_size

    @property
    def converted_size(self) -> int:
        return self._converted_size

    @property
    def saved_bytes(self) -> int:
        return self._original_size - self._converted_size

    @property
    def compression_ratio(self) -> float:
        if self._original_size <= 0:
            return 0.0
        return (1 - self._converted_size / self._original_size) * 100


@frozen
class PreviewResult:
    _original_preview_bytes: bytes
    _converted_bytes: bytes
    _original_size: int
    _converted_size: int
    _original_dimensions: tuple[int, int]
    _converted_dimensions: tuple[int, int]

    @property
    def original_preview_bytes(self) -> bytes:
        return self._original_preview_bytes

    @property
    def converted_bytes(self) -> bytes:
        return self._converted_bytes

    @property
    def original_size(self) -> int:
        return self._original_size

    @property
    def converted_size(self) -> int:
        return self._converted_size

    @property
    def original_dimensions(self) -> tuple[int, int]:
        return self._original_dimensions

    @property
    def converted_dimensions(self) -> tuple[int, int]:
        return self._converted_dimensions

    @property
    def saved_bytes(self) -> int:
        return self._original_size - self._converted_size

    @property
    def compression_ratio(self) -> float:
        if self._original_size <= 0:
            return 0.0
        return (1 - self._converted_size / self._original_size) * 100
