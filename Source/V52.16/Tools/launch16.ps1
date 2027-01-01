$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$blender='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
if(!(Test-Path -LiteralPath $blender)){$blender=(Get-Command blender.exe -ErrorAction Stop).Source}
$file=(Get-ChildItem -LiteralPath (Join-Path $root 'Blender') -Filter 'V52.16-*.blend' | Select-Object -First 1).FullName
$script=(Resolve-Path -LiteralPath (Join-Path $root 'Tools\preview16.py')).Path
if(!$file){throw 'Please place the V52.16 .blend file in the Blender folder.'}
$path=Join-Path $root 'Temp'
if(!(Test-Path -LiteralPath $path)){New-Item -ItemType Directory -Path $path | Out-Null}
$proc=Start-Process -FilePath $blender -ArgumentList @('--disable-autoexec','--offline-mode',('"' + $file + '"'),'-P',('"' + $script + '"')) -WorkingDirectory $root -RedirectStandardOutput (Join-Path $path 'viewer.log') -RedirectStandardError (Join-Path $path 'viewer.err') -PassThru
for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;$proc.Refresh();if($proc.HasExited -or ((Get-Content -LiteralPath (Join-Path $path 'viewer.log') -Tail 10 -ErrorAction SilentlyContinue) -match 'V52.16 READY')){break}}
$proc | Select-Object Id,MainWindowTitle,HasExited
Get-Content -LiteralPath (Join-Path $path 'viewer.log') -Tail 5 -Encoding utf8
Get-Content -LiteralPath (Join-Path $path 'viewer.err') -Tail 5 -Encoding utf8
