param([switch]$Fixture,[switch]$Screens,[string]$Page='',[string[]]$Modes=@('grid','slide','ref','cuts','full','parts','gray','assembly'))
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$dir=Join-Path $root 'Temp\showQA'
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
if(!$Page){
  if($Fixture){ $Page=Join-Path $root 'Temp\show-fixture.html' }
  else{
    $pages=@(Get-ChildItem -LiteralPath (Join-Path $root 'Delivery') -Filter '*V52.8*.html')
    if($pages.Count -ne 1){throw 'Expected one V52.8 viewer'}
    $Page=$pages[0].FullName
  }
}
$Page=(Resolve-Path -LiteralPath $Page).Path
if(!(Test-Path -LiteralPath $engine)){throw 'Microsoft Edge not found'}
$base=[IO.File]::ReadAllText($Page)
$code=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'showcheck.js'))
$file=Join-Path $dir 'probe.html'
function Write-ViewerProbe([string]$JavaScript,[int]$Width) {
 $doc=$base.Replace('</body>',"<script>$JavaScript</script></body>")
 # Pin mobile width inside an inline frame. Edge clamps top-level windows to a larger width.
 if($Width -lt 500){
   $inner=$doc.Replace('&','&amp;').Replace('"','&quot;')
   $doc='<!DOCTYPE html><html><head><meta charset="utf-8"><style>iframe,body{margin:0;border:0;display:block}</style></head><body><iframe width="'+$Width+'" height="950" srcdoc="'+$inner+'"></iframe></body></html>'
 }
 [IO.File]::WriteAllText($file,$doc,[Text.UTF8Encoding]::new($false))
}
foreach ($w in @(1400,390)) {
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--no-default-browser-check','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$dir+'\Profile"'),'--virtual-time-budget=40000',('--window-size='+$w+',950'))
 Write-ViewerProbe $code $w
 $stdout=Join-Path $dir ('dom'+$w+'.txt')
 $stderr=Join-Path $dir ('error'+$w+'.txt')
 $arguments=$flags+@('--dump-dom',([uri]$file).AbsoluteUri)
 $browser=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $arguments -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
 if(!$browser.WaitForExit(90000)){throw 'Browser verification timeout'}
 Start-Sleep -Milliseconds 350
 $dom=[IO.File]::ReadAllText($stdout)
 if(!$dom.Contains('<body>PASS V528 ')){
    Write-Output $dom.Substring([Math]::Max(0,$dom.Length-580))
    throw 'Viewer test failed'
 }
 Write-Output ([regex]::Match($dom,'PASS V528 \d+').Value)
 if(($w -lt 500) -and !$dom.Contains("PASS V528 $w")){throw 'Mobile viewport mismatch'}
 if($Screens){
  foreach ($test in $Modes){
    if($test -notin @('grid','slide','ref','cuts','full','parts','gray','assembly')){throw 'Unknown mode'}
    Write-ViewerProbe "act('mode','$test')" $w
    $img=Join-Path $dir ($test+$w+'.png')
    $arguments=$flags+@(('--screenshot="'+$img+'"'),([uri]$file).AbsoluteUri)
    $browser=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $arguments -PassThru -RedirectStandardError $stderr
    if(!$browser.WaitForExit(45000)){throw 'Screenshot timeout'}
    Start-Sleep -Milliseconds 150
  }
 }
}
