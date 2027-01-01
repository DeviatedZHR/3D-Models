@echo off
cd /d "%~dp0"
python -B -X utf8 pilot.py build
if errorlevel 1 (pause & exit /b 1)
start "" "Build\V62\index.html"
