@echo off
setlocal
set "BLENDER=E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
if not exist "%BLENDER%" set "BLENDER=blender.exe"
if not exist "%~dp0Blender\V52.14-*.blend" (
  echo Put the V52.14 .blend file in the Blender folder next to this launcher.
  pause
  exit /b 1
)
for %%F in ("%~dp0Blender\V52.14-*.blend") do (
  start "V52.14" "%BLENDER%" --disable-autoexec --offline-mode "%%~fF" -P "%~dp0Tools\preview14.py"
  exit /b
)
