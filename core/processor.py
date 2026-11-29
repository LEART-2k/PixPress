from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps
from attrs import frozen
import core.protocols as proto
from core.models import ConversionConfig, ConversionResult, DEFAULT_FILENAME_SUFFIX, ImageFormat, PreviewResult
from statuses import MISSING

SUPPORTED_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"})
DEFAULT_BACKGROUND_COLOR = (255, 255, 255)
PNG_COMPRESSION_LEVEL = 6


@frozen
class PillowImageProcessor(proto.ImageProcessor):
    _background_color: tuple[int, int, int] = DEFAULT_BACKGROUND_COLOR

    def process(self,
                source_path: Path,
                output_dir: Path,
                config: ConversionConfig,
                index: int = 1) -> ConversionResult:
        if not source_path.exists():
            raise FileNotFoundError(f"File not found: {source_path}")

        output_dir.mkdir(parents=True, exist_ok=True)
        original_size = source_path.stat().st_size
        output_path = self._build_output_path(source_path, output_dir, config, index)

        with Image.open(source_path) as raw_image:
            exif_bytes = raw_image.info.get("exif")
            oriented = self._prepare_orientation(raw_image)
            processed = self._process_pil_image(oriented, config)
            self._save_image(processed, output_path, config, exif_bytes)

        converted_size = output_path.stat().st_size
        return ConversionResult(source_path, output_path, original_size, converted_size)

    def render_preview(self,
                       source_path: Path,
                       config: ConversionConfig) -> PreviewResult:
        if not source_path.exists():
            raise FileNotFoundError(f"File not found: {source_path}")

        original_size = source_path.stat().st_size

        with Image.open(source_path) as raw_image:
            exif_bytes = raw_image.info.get("exif")
            oriented = self._prepare_orientation(raw_image)
            original_dimensions = oriented.size

            original_buffer = BytesIO()
            oriented.save(original_buffer, format="PNG", compress_level=1)

            processed = self._process_pil_image(oriented, config)
            converted_dimensions = processed.size

            converted_buffer = BytesIO()
            self._save_image(processed, converted_buffer, config, exif_bytes)

        converted_bytes = converted_buffer.getvalue()
        return PreviewResult(
            original_preview_bytes=original_buffer.getvalue(),
            converted_bytes=converted_bytes,
            original_size=original_size,
            converted_size=len(converted_bytes),
            original_dimensions=original_dimensions,
            converted_dimensions=converted_dimensions,
        )

    def _process_pil_image(self, oriented_image: Image.Image, config: ConversionConfig) -> Image.Image:
        resized = self._resize_if_needed(oriented_image, config)
        return self._normalize_mode(resized, config.target_format)

    @staticmethod
    def _prepare_orientation(image: Image.Image) -> Image.Image:
        transposed = ImageOps.exif_transpose(image)
        return transposed if transposed is not None else image.copy()

    @staticmethod
    def _resize_if_needed(image: Image.Image, config: ConversionConfig) -> Image.Image:
        if config.max_width is MISSING:
            return image

        max_width = int(config.max_width)
        width, height = image.size
        if width <= max_width:
            return image

        ratio = max_width / width
        new_height = max(1, round(height * ratio))
        return image.resize((max_width, new_height), Image.Resampling.LANCZOS)

    def _normalize_mode(self, image: Image.Image, target_format: ImageFormat) -> Image.Image:
        if target_format == ImageFormat.JPEG:
            if image.mode in ("RGBA", "LA", "PA", "P", "RGBa"):
                rgba_image = image.convert("RGBA")
                background = Image.new("RGBA", rgba_image.size, (*self._background_color, 255))
                composited = Image.alpha_composite(background, rgba_image)
                return composited.convert("RGB")
            if image.mode != "RGB":
                return image.convert("RGB")
            return image

        if image.mode in ("P", "PA", "LA", "RGBa"):
            return image.convert("RGBA")

        if image.mode not in ("RGB", "RGBA", "L"):
            return image.convert("RGB")

        return image

    @staticmethod
    def _build_output_path(source_path: Path,
                           output_dir: Path,
                           config: ConversionConfig,
                           index: int) -> Path:
        if config.rename_pattern is MISSING:
            suffix = config.filename_suffix.strip()
            stem = f"{source_path.stem}{suffix}" if suffix else source_path.stem
        else:
            pattern = str(config.rename_pattern).strip()
            formatted_num = f"{index:03d}"
            if "{num}" in pattern:
                stem = pattern.replace("{num}", formatted_num)
            else:
                stem = f"{pattern}_{formatted_num}" if pattern else formatted_num

        candidate = output_dir / f"{stem}{config.target_format.extension}"
        if candidate.resolve() == source_path.resolve():
            candidate = output_dir / f"{source_path.stem}{DEFAULT_FILENAME_SUFFIX}{config.target_format.extension}"
        return candidate

    @staticmethod
    def _save_image(image: Image.Image,
                    output: Path | BytesIO,
                    config: ConversionConfig,
                    exif_bytes: bytes | None) -> None:
        save_kwargs: dict[str, object] = {}

        if not config.strip_exif and isinstance(exif_bytes, bytes) and exif_bytes.startswith(b"Exif"):
            save_kwargs["exif"] = exif_bytes

        if config.target_format == ImageFormat.WEBP:
            save_kwargs["quality"] = config.quality
            save_kwargs["method"] = 4
        elif config.target_format == ImageFormat.JPEG:
            save_kwargs["quality"] = config.quality
            save_kwargs["optimize"] = True
        elif config.target_format == ImageFormat.PNG:
            save_kwargs["optimize"] = True
            save_kwargs["compress_level"] = PNG_COMPRESSION_LEVEL

        image.save(output, format=config.target_format.value, **save_kwargs)
