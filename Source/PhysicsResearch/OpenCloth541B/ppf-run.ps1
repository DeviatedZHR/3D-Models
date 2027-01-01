param([string]$Trial='ppfThird')
$ErrorActionPreference='Stop'
$trials=@{
 ppfFlow=@(0,171,'third',12,0.8,0.0015)
 ppfB=@(0,171,'third',6,650,0.0015)
 ppfSoft=@(0,171,'third',9,12,0.0015)
 ppfFree=@(130,171,'col',4,0,0)
 ppfG=@(130,171,'col',4,20,0.0015)
 ppfH=@(130,171,'col',4,500,0.0015)
 ppfS=@(130,171,'col',4,5000,0.0015)
 ppfThird=@(130,171,'third',4,5000,0.0015)
}
if(-not $trials.ContainsKey($Trial)){ throw "Unknown trial" }
$opt=$trials[$Trial]
$d=Join-Path $PSScriptRoot 'Temp\ppf'
$homeDir=Join-Path $PSScriptRoot 'Temp\sandbox'
[void][IO.Directory]::CreateDirectory($homeDir)
$env:USERPROFILE=$homeDir
$env:HOME=$homeDir
$env:PYTHONPATH=$d
$env:PATH=$d+'\python;'+$d+'\python\Scripts;'+$d+'\bin;'+$d+'\mingit\cmd;'+$env:PATH
$env:PPF_DATA_DIR=$homeDir
$env:LOCALAPPDATA=$homeDir
$env:APPDATA=$homeDir
$env:MPLCONFIGDIR=$homeDir
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:RUST_LOG='info'
$pp=Join-Path $d 'python\python.exe'
if(-not (Test-Path -LiteralPath $pp)){ throw "Run prepare.py first" }
& $pp -B -X utf8 (Join-Path $PSScriptRoot 'zozo.py') $Trial @opt
if($LASTEXITCODE -ne 0){throw "PPF trial failed"}