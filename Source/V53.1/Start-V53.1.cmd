@echo off
setlocal
set "BLENDER=E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
if not exist "%BLENDER%" set "BLENDER=blender.exe"
if not exist "%~dp0Blender\V53.1-*.blend" (
  echo Put the V53.1 .blend file in the Blender folder next to this launcher.
  pause
  exit /b 1
)
for %%F in ("%~dp0Blender\V53.1-*.blend") do (
  start "V53.1" "%BLENDER%" --disable-autoexec --offline-mode "%%~fF" -P "%~dp0Tools\preview531.py"
  exit /b
)


