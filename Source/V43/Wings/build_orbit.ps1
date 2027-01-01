param([string]$Blender='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe',[int]$From=0)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
  if ($From -eq 0) {python orbit.py; if ($LASTEXITCODE -ne 0) { throw 'Page generation failed' }}
  for ($chunk=$From;$chunk -lt 6;$chunk++) {
    $j="wing43part$chunk"
    & ../Work/edge.ps1 -page "Scratch/orbit.html?chunk=$chunk" -job $j -flags '--virtual-time-budget=5000' -maxSeconds 110
    python orbit.py $j
    if ($LASTEXITCODE -ne 0) { throw "WebGL capture failed at $chunk" }
  }
  python orbit.py merge
  if ($LASTEXITCODE -ne 0) { throw 'WebGL assembly failed' }
  python order_check.py
  & $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python encode.py *> Scratch/encode.log
  if ($LASTEXITCODE -ne 0) { Get-Content Scratch/encode.log -Tail 20; throw 'Encoding or readback failed' }
  Get-Content Scratch/encode.log -Tail 10
} finally {
  Pop-Location
}
