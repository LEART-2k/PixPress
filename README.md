<div align="center">

# PixPress

**Fast, lightweight desktop batch image converter & optimizer built with Python, PyQt6, and Pillow.**

[![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=flat-square)](#)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/UI-PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![Pillow](https://img.shields.io/badge/Engine-Pillow-blue?style=flat-square)](https://python-pillow.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

```text
╔══════════════════════════════════════════════════════╗
║   🚧   I N   D E V E L O P M E N T   •   В   Р А З Р А Б О Т К Е   🚧   ║
╚══════════════════════════════════════════════════════╝
```

[English](#english) • [Русский](#русский)

</div>

---

<a name="english"></a>
## 🇬🇧 English

### Overview
**PixPress** is an offline desktop utility designed for quick batch compression, resizing, and format conversion of images without uploading files to third-party web services. Built with a clean modular architecture separating the `Pillow` processing core from the `PyQt6` graphical interface.

> **Note:** The project is currently under active development. Pre-built binaries and installation instructions will be available with the `v1.0.0` release.

### Key Features
* **Multi-Format Conversion:** Convert images between **WebP**, **JPEG**, and **PNG** with adjustable compression quality (`1–100%`).
* **Drag-and-Drop Support:** Drop individual images or entire nested folders directly into the queue window (`Delete` / `Backspace` to remove selected items).
* **Non-Blocking Multi-Threading:** Batch processing runs in a dedicated `QThread` worker with real-time progress tracking and safe cancellation.
* **Smart Resizing:** Proportional downscaling using high-quality `LANCZOS` resampling with automatic upscaling protection.
* **Privacy & EXIF Handling:** Automatically applies EXIF orientation (`exif_transpose`) before stripping camera metadata and geolocation tags.
* **Safe Transparency Conversion:** Automatically composites transparent (`RGBA` / `P`) images onto a clean background when exporting to `JPEG`.
* **Batch Renaming:** Rename output files on the fly using custom templates like `photo_{num}` (`photo_001.webp`, `photo_002.webp`, etc.).

### Project Structure
```text
PixPress/
├── main.py                  # Application entry point
├── statuses.py              # Sentinel status objects (MISSING, INVALID)
├── requirements.txt         # Project dependencies
├── core/
│   ├── models.py            # Immutable data models (ConversionConfig, ConversionResult)
│   ├── protocols.py         # Abstract processor interfaces
│   └── processor.py         # Pillow-based image processing implementation
└── ui/
    ├── main_window.py       # Main application window and layout
    ├── drop_zone.py         # Custom QListWidget with recursive folder Drag-and-Drop
    └── worker.py            # QThread background worker for batch tasks
```

### Roadmap
* [ ] Interactive **Before / After** split-view preview with live file size calculation
* [ ] Switchable UI themes with custom wallpapers (*Nordic Frost*, *Cyberpunk*, *Vice Sunset*, *Furry Cozy*, *Midnight Studio*, *Clean Daylight*, *Obsidian Mint*)
* [ ] Standalone `.exe` build and `v1.0.0` public release

---

<a name="русский"></a>
## 🇷🇺 Русский

### О проекте
**PixPress** — автономная десктопная утилита для быстрого пакетного сжатия, изменения размера и конвертации изображений без загрузки файлов на сторонние сайты. Проект построен на модульной архитектуре с чётким разделением ядра обработки (`Pillow`) и графического интерфейса (`PyQt6`).

> **Примечание:** Проект находится в активной разработке. Готовая сборка и инструкция по установке появятся вместе с выходом версии `v1.0.0`.

### Основные возможности
* **Конвертация форматов:** перевод изображений в **WebP**, **JPEG** и **PNG** с гибкой настройкой качества сжатия (`1–100%`).
* **Удобный Drag-and-Drop:** перетаскивание как отдельных картинок, так и целых папок с подпапками прямо в окно очереди (удаление выделенных файлов клавишей `Delete`).
* **Многопоточная обработка:** конвертация выполняется в фоновом потоке `QThread` — интерфейс не зависает на больших папках, отображает прогресс и поддерживает безопасную отмену.
* **Умный ресайз:** пропорциональное уменьшение ширины с фильтром `LANCZOS` и защитой от растягивания маленьких картинок.
* **Очистка EXIF-метаданных:** корректный поворот фото по тегам ориентации перед удалением геолокации и данных камеры.
* **Безопасная работа с прозрачностью:** автоматическая подстановка фона при конвертации прозрачных `PNG` в `JPEG`.
* **Пакетное переименование:** генерация имён по шаблону вида `photo_{num}` (`photo_001.webp`, `photo_002.webp` и т.д.).

### Архитектура проекта
```text
PixPress/
├── main.py                  # Точка входа в приложение
├── statuses.py              # Объекты-статусы (MISSING, INVALID)
├── requirements.txt         # Зависимости проекта
├── core/
│   ├── models.py            # Неизменяемые модели данных (ConversionConfig, ConversionResult)
│   ├── protocols.py         # Абстрактные интерфейсы обработчика
│   └── processor.py         # Логика обработки изображений на базе Pillow
└── ui/
    ├── main_window.py       # Главное окно приложения
    ├── drop_zone.py         # Виджет списка с поддержкой Drag-and-Drop папок и файлов
    └── worker.py            # Фоновый QThread-воркер для пакетной обработки
```

### Планы развития (Roadmap)
* [ ] Интерактивный предпросмотр **«До / После»** со шторкой и расчётом экономии места в реальном времени
* [ ] Переключаемые темы оформления с фоновыми обоями (*Nordic Frost*, *Cyberpunk*, *Vice Sunset*, *Furry Cozy*, *Midnight Studio*, *Clean Daylight*, *Obsidian Mint*)
* [ ] Сборка автономного `.exe` и выход первого релиза `v1.0.0`

---

## License
Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.
