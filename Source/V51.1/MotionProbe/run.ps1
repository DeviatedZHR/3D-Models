[CmdletBinding()]
param([switch] $Quick,[switch] $Base,[string] $Blender='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe')
$ErrorActionPreference='Stop'
$probe=Join-Path $PSScriptRoot 'probe.py'
$arguments=@('-b','--factory-startup','--offline-mode','--disable-autoexec','--threads','2','--python-exit-code','1','-P',$probe,'--')
if ($Base) { $arguments+='--base' } else { $arguments+='--all' }
if ($Quick) { $arguments+='--quick' }
& $Blender @arguments
if ($LASTEXITCODE -ne 0) { throw 'V51.1 read-only motion probe failed.' }
