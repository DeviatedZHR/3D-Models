@echo off
cd /d "%~dp0"
python -B -X utf8 history.py --fetch
pause
