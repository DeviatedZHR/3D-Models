$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$blender='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$src=Get-FileHash -LiteralPath '..\master.blend'
& $blender --factory-startup -b --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P export.py *> export.log
if($LASTEXITCODE -ne 0){Get-Content export.log -Tail 14;throw 'Failed to export'}
$meta=Get-Content metadata.json -Raw|ConvertFrom-Json
if($src.Hash -ne $meta.hash) {throw 'source has changed'}
Get-Content -LiteralPath export.log -Tail 5
& "$PSScriptRoot\qa35.ps1"

