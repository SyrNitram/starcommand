@echo off
rem Build onedir de StarCommand Fork (fork autonome — ne touche pas aux originaux)
cd /d "%~dp0"
.venv\Scripts\python -m PyInstaller --clean --noconfirm --onedir --windowed ^
  --name StarCommandFork ^
  --icon assets\icon_window.png ^
  --add-data "assets;assets" ^
  --add-data "web;web" ^
  --add-data "layouts;layouts" ^
  --add-data "panels;panels" ^
  --add-data "elements;elements" ^
  --collect-all qrcode ^
  app.py
echo.
echo Build termine -^> dist\StarCommandFork\StarCommandFork.exe
pause