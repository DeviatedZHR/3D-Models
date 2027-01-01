param([Parameter(Mandatory=$true)][string]$Blender,[string]$HostPython=(Get-Command python).Source,[switch]$RecomputeD,[switch]$Stills)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $PSScriptRoot 'nbcache')
$env:HELD_DIAG=if($Stills){'1'}else{'0'}
if($RecomputeD) {
 & $Blender -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 -P measure.py --
 if($LASTEXITCODE -ne 0){throw 'Baseline audit failed'}
}
& $Blender -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 -P run.py -- $HostPython
if($LASTEXITCODE -ne 0){throw 'Validation failed'}
& $HostPython report.py
if($LASTEXITCODE -ne 0){throw 'Report failed'}

