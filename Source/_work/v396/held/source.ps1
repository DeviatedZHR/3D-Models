param([Parameter(Mandatory=$true)][string]$Blender)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python ../../v385/retarget.py '../../v385/data/hold/Walk_Random_Speed_Transitions_Take_001.bvh' speed396 --start 3400 --end 3760 --out .
if($LASTEXITCODE -ne 0){throw "retarget failed"}
& $Blender -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 -P create_new.py -- sample
if($LASTEXITCODE -ne 0){throw "sample failed"}
python ../../v395/pressure.py (Join-Path $PSScriptRoot sample396) (Join-Path $PSScriptRoot cage396)
if($LASTEXITCODE -ne 0){throw "pressure failed"}
& $Blender -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 -P create_new.py -- finish
if($LASTEXITCODE -ne 0){throw "finish failed"}

