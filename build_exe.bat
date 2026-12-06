@echo off
rem Rebuild du .exe StarCommand Fork (onedir, sans console, icone + assets + web packed)
cd /d "%~dp0"
.venv\Scripts\python -m PyInstaller --clean --noconfirm --onedir --windowed ^
  --name StarCommandFork ^
  --icon assets\icon_window.png ^
  --add-data "assets;assets" --add-data "web;web" --collect-all qrcode ^
  app.py
echo.
echo Build termine -^> dist\StarCommandFork\StarCommandFork.exe
pause