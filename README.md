<div align="center">

# PixPress

**Fast, lightweight desktop batch image converter & optimizer built with Python, PyQt6, and Pillow.**

[![Release](https://img.shields.io/badge/Release-v1.0.0-88C0D0?style=flat-square)](https://github.com/LEART-2k/PixPress/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20%7C%20Linux-blue?style=flat-square)](#)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/UI-PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

[English](#english) • [Русский](#русский)

</div>

---

<a name="english"></a>
## 🇬🇧 English

### Overview
**PixPress** is an offline desktop utility designed for quick batch compression, resizing, and format conversion of images without uploading files to third-party web services. Built with a clean modular architecture separating the `Pillow` processing core from the `PyQt6` graphical interface.

### Screenshots
<!-- Drag and drop your screenshots here in the GitHub web editor -->
*Main window & Before/After split preview screenshots coming soon.*

### Key Features
* **Multi-Format Conversion:** Convert images between **WebP**, **JPEG**, and **PNG** with adjustable compression quality (`1–100%`).
* **Interactive Before / After Preview:** Drag the vertical split slider to compare original vs. compressed quality side by side with real-time file size and savings calculation.
* **7 Switchable Themes & Wallpapers:** Includes *Nordic Frost* (default), *Cyberpunk 2077*, *Vice Sunset (GTA 6)*, *Furry Cozy*, *Midnight Studio*, *Clean Daylight*, and *Obsidian Mint* with customizable wallpaper dimming and support for custom background images.
* **Drag-and-Drop Support:** Drop individual images or entire nested folders directly into the queue window (`Delete` / `Backspace` to remove selected items).
* **Non-Blocking Multi-Threading:** Batch processing runs in a dedicated `QThread` worker with real-time progress tracking and safe cancellation.
* **Smart Resizing & Privacy:** Proportional `LANCZOS` downscaling, automatic EXIF orientation handling before stripping camera metadata, safe transparency compositing for `JPEG`, and customizable output suffix (`_pressed` by default) or batch renaming templates (`photo_{num}`).

### Installation & Usage

#### Option 1: Windows Installer (Recommended)
1. Download **`PixPress-Setup-1.0.0.exe`** from the [Releases](https://github.com/LEART-2k/PixPress/releases/latest) page.
2. Run the installer and follow the setup wizard.
3. On first launch, choose your default output folder (saved automatically in `%LOCALAPPDATA%\PixPress\settings.json`).

#### Option 2: Run from Source (Windows / Linux)
```bash
git clone [https://github.com/LEART-2k/PixPress.git](https://github.com/LEART-2k/PixPress.git)
cd PixPress
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Project Structure
```text
PixPress/
├── main.py                  # Application entry point
├── statuses.py              # Sentinel status objects (MISSING, INVALID)
├── requirements.txt         # Project dependencies
├── assets/                  # App icons and stock theme wallpapers
├── core/
│   ├── models.py            # Immutable data models (ConversionConfig, PreviewResult)
│   ├── protocols.py         # Abstract processor interfaces
│   ├── processor.py         # Pillow-based batch & in-memory preview processor
│   └── settings.py          # Cross-platform JSON settings manager
├── ui/
│   ├── main_window.py       # Main application window
│   ├── drop_zone.py         # Custom QListWidget with recursive folder Drag-and-Drop
│   ├── worker.py            # QThread background worker for batch tasks
│   ├── split_preview.py     # Interactive Before/After split-view widget
│   ├── preview_dialog.py    # Live preview dialog synchronized with main settings
│   ├── settings_dialog.py   # Application & wallpaper settings dialog
│   ├── about_dialog.py      # About dialog
│   └── themes.py            # Theme engine, QSS generator, and wallpaper renderer
└── installer/               # Icon generator, PyInstaller spec, and Inno Setup script
```

### Roadmap
* [x] Interactive **Before / After** split-view preview with live file size calculation
* [x] 7 switchable UI themes with custom wallpapers and dimming control
* [x] Standalone Windows installer (`v1.0.0`)
* [ ] Text & PNG logo **Watermarking**
* [ ] **Smart Crop** presets (`1:1`, `16:9`, `9:16`)
* [ ] Preserve nested folder structure on directory export & one-click `.zip` packaging

---

<a name="русский"></a>
## 🇷🇺 Русский

### О проекте
**PixPress** — автономная десктопная утилита для быстрого пакетного сжатия, изменения размера и конвертации изображений без загрузки файлов на сторонние сайты. Проект построен на модульной архитектуре с чётким разделением ядра обработки (`Pillow`) и графического интерфейса (`PyQt6`).

### Скриншоты
<!-- Перетащите скриншоты сюда в веб-редакторе GitHub -->
*Скриншоты главного окна и шторки «До / После» будут добавлены здесь.*

### Основные возможности
* **Конвертация форматов:** перевод изображений в **WebP**, **JPEG** и **PNG** с гибкой настройкой качества сжатия (`1–100%`).
* **Интерактивный предпросмотр «До / После»:** вертикальная перетаскиваемая шторка для сравнения оригинала и сжатой версии с мгновенным расчётом веса и экономии места.
* **7 тем оформления и фоновые обои:** *Nordic Frost* (по умолчанию), *Cyberpunk 2077*, *Vice Sunset (GTA 6)*, *Furry Cozy*, *Midnight Studio*, *Clean Daylight* и *Obsidian Mint* с настройкой затемнения и возможностью выбрать любой свой фон.
* **Удобный Drag-and-Drop:** перетаскивание как отдельных картинок, так и целых папок с подпапками прямо в окно очереди (удаление выделенных файлов клавишей `Delete`).
* **Многопоточная обработка:** конвертация выполняется в фоновом потоке `QThread` — интерфейс не зависает на больших папках, отображает прогресс и поддерживает безопасную отмену.
* **Умный ресайз и метаданные:** пропорциональное уменьшение ширины (`LANCZOS`), поворот по EXIF перед очисткой тегов, безопасная подстановка фона для `JPEG` и настраиваемый суффикс имени (`_pressed` по умолчанию) или шаблон `photo_{num}`.

### Установка и запуск

#### Вариант 1: Установщик для Windows (Рекомендуется)
1. Скачайте **`PixPress-Setup-1.0.0.exe`** со страницы [Releases](https://github.com/LEART-2k/PixPress/releases/latest).
2. Запустите установщик и следуйте инструкциям мастера.
3. При первом запуске выберите папку для сохранения готовых изображений (выбор запомнится автоматически в `%LOCALAPPDATA%\PixPress\settings.json`).

#### Вариант 2: Запуск из исходного кода (Windows / Linux)
```bash
git clone [https://github.com/LEART-2k/PixPress.git](https://github.com/LEART-2k/PixPress.git)
cd PixPress
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Планы развития (Roadmap)
* [x] Интерактивный предпросмотр **«До / После»** со шторкой и расчётом экономии места в реальном времени
* [x] 7 переключаемых тем оформления с обоями и регулировкой затемнения
* [x] Установщик для Windows (`v1.0.0`)
* [ ] Наложение текстовых и графических **водяных знаков (Watermark)**
* [ ] **Умная обрезка (Smart Crop)** под готовые пропорции (`1:1`, `16:9`, `9:16`)
* [ ] Сохранение исходной структуры вложенных папок и упаковка результата в `.zip`

---

## License
Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.