@echo off
cd /d "%~dp0"
python tools\make_version_info.py || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "UGC Tracker 45s" ^
  --icon "assets\icon.ico" ^
  --version-file "build\version_info.txt" ^
  --add-data "web;web" ^
  --add-data "assets;assets" ^
  --collect-all webview ^
  --collect-all clr_loader ^
  --collect-all pythonnet ^
  --hidden-import clr ^
  --exclude-module numpy ^
  --exclude-module matplotlib ^
  --exclude-module customtkinter ^
  --exclude-module PIL ^
  --hidden-import winrt.windows.ui.notifications ^
  --hidden-import winrt.windows.data.xml.dom ^
  ugc_web.py
