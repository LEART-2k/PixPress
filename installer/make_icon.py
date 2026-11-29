from pathlib import Path

from PIL import Image, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
ICON_PNG_PATH = ASSETS_DIR / "icon.png"
ICON_ICO_PATH = ASSETS_DIR / "icon.ico"
ICON_SIZES = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]


def generate_app_icon() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    size = 512
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (24, 24, size - 24, size - 24),
        radius=108,
        fill=(46, 52, 64, 255),
        outline=(136, 192, 208, 255),
        width=18,
    )

    draw.rounded_rectangle(
        (88, 108, size - 88, size - 152),
        radius=32,
        fill=(34, 40, 50, 255),
        outline=(136, 192, 208, 220),
        width=10,
    )

    draw.polygon(
        [(112, 336), (206, 212), (286, 304), (336, 248), (400, 336)],
        fill=(136, 192, 208, 255),
    )

    draw.ellipse((318, 138, 374, 194), fill=(235, 203, 139, 255))

    draw.rounded_rectangle(
        (144, 386, size - 144, 424),
        radius=19,
        fill=(136, 192, 208, 255),
    )

    preview_png = image.resize((256, 256), Image.Resampling.LANCZOS)
    preview_png.save(ICON_PNG_PATH, format="PNG")
    image.save(ICON_ICO_PATH, format="ICO", sizes=ICON_SIZES)


if __name__ == "__main__":
    generate_app_icon()
    print(f"Иконки созданы:\n  {ICON_PNG_PATH}\n  {ICON_ICO_PATH}")