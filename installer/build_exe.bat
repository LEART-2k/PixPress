@echo off
chcp 65001 >nul
cd /d "%~dp0\.."

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo Установка PyInstaller...
    pip install pyinstaller
)

if not exist "assets\icon.ico" (
    python installer\make_icon.py
)

echo Сборка PixPress.exe...
pyinstaller --clean --noconfirm installer\PixPress.spec

if errorlevel 1 (
    echo Ошибка при сборке!
    pause
    exit /b 1
)

echo.
echo Готово! Собранное приложение находится в папке: dist\PixPress
pause