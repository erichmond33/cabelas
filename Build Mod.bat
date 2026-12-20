@echo off
if "%~1"=="" (
  echo Drag your original Outdoor Adventures USA ISO onto this file.
  pause
  exit /b 1
)
py -3 "%~dp0mod.py" windows "%~f1"
if errorlevel 1 (
  echo Build failed. Check the error above and ensure Python 3 and py are installed.
) else (
  echo Open Outdoor-Mod.iso in PCSX2.
)
pause
