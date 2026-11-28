@echo off
rem Rebuild du .exe StarCommand (onedir, sans console, icone + assets packes)
cd /d "%~dp0"
python -m PyInstaller --clean --noconfirm --onedir --windowed ^
  --name StarCommand ^
  --icon assets\icon_window.png ^
  --add-data "assets;assets" --collect-all qrcode ^
  app.py
echo.
echo Build termine -> dist\StarCommand\StarCommand.exe
pause
