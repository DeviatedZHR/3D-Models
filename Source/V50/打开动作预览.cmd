@echo off
cd /d "%~dp0"
python -B -X utf8 keystone.py preview --port 0
if errorlevel 1 pause
