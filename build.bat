@echo off
cd /d "%~dp0"
python tools\make_version_info.py || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "UGC Tracker 45s" ^
  --icon "assets\icon.ico" ^
  --version-file "build\version_info.txt" ^
  --add-data "assets;assets" ^
  --collect-data customtkinter ^
  --exclude-module numpy ^
  --exclude-module matplotlib ^
  ugc_tracker.py
