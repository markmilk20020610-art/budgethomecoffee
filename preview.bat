@echo off
REM Local preview: builds dist_local and serves it at http://localhost:8080
cd /d "%~dp0"
python scripts\build.py --local
start "" http://localhost:8080
python -m http.server 8080 -d dist_local
