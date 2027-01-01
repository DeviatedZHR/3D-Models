param([string]$Blender="E:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe")
$ErrorActionPreference='Stop'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:OPENBLAS_NUM_THREADS='1'
$work=(Resolve-Path -LiteralPath $PSScriptRoot).Path
foreach($script in @("probe_blender.py","uv_probe.py","upper_uv.py")){
  $tool=Join-Path $work $script
  $log=Join-Path $work ($script+'.log')
  & $Blender -b --factory-startup --disable-autoexec --offline-mode -t 2 --python-exit-code 1 -P $tool -- B1 *> $log
  if($LASTEXITCODE -ne 0){Get-Content -LiteralPath $log -Tail 12;throw "Blender failed for $script"}
}
& python -B -X utf8 (Join-Path $work 'bridge_page.py')
if($LASTEXITCODE -ne 0){throw 'Page validation failed'}

