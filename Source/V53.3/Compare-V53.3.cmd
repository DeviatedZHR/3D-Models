@echo off
setlocal
set "BLENDER=E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
if not exist "%BLENDER%" set "BLENDER=blender.exe"
start "V53.3 Preview" "%BLENDER%" --factory-startup --disable-autoexec --offline-mode -P "%~dp0Tools\comparison533.py"
exit /b
