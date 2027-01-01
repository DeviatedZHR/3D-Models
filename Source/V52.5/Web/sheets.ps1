$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$dir=Split-Path -Parent $PSScriptRoot
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$work=Join-Path $dir 'Temp'
$items=Get-Content -LiteralPath (Join-Path $work 'sheets.json') -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($i in $items) {
 $dest=Join-Path $dir ('Delivery\'+$i.name)
 $out=Join-Path $work ($i.tag+'.png')
 $page=Join-Path $work ($i.tag+'.html')
 $log=Join-Path $work ($i.tag+'.edge.log')
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\SheetProfile"'),'--virtual-time-budget=10000',('--window-size='+$i.w+','+$i.h),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
 $p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
 if(!$p.WaitForExit(60000)){throw 'Timeout'}
 Start-Sleep -Milliseconds 200
 $data=[IO.File]::ReadAllBytes($out)
 if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $i.w -or ($data[22]*256+$data[23]) -ne $i.h) {throw 'Invalid plate size'}
 [IO.File]::WriteAllBytes($dest,$data)
 Write-Output $dest
}
