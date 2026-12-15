@echo off
REM Daily pipeline - runs fully on D drive.
cd /d "%~dp0"
python scripts\generate.py --count 1
if errorlevel 1 goto :end
python scripts\build.py
:end
echo.
echo Done. Open dist\index.html or run preview.bat
