param([switch]$Preview)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$work=Join-Path $root 'Temp'
$arglist=@('-B','-X','utf8',(Join-Path $PSScriptRoot 'alloy_plate.py'))
if($Preview){$arglist+='preview'}
& python @arglist
if($LASTEXITCODE -ne 0){throw 'Alloy layout failed'}
$i=Get-Content -LiteralPath (Join-Path $work 'alloy-layout.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$page=Join-Path $work 'alloy-sheet.html'
$out=Join-Path $work ('alloy-sheet-'+[guid]::NewGuid().ToString('N')+'.png')
$log=Join-Path $work 'alloy-sheet-edge.log'
$dest=Join-Path $root 'Delivery\基石少女-V52.7-银饰与纹路.png'
if($Preview){$dest=Join-Path $work 'alloy-sheet-preview.png'}
$flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\alloy-profile"'),'--virtual-time-budget=5000',('--window-size='+$i.w+','+$i.h),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
if(!$p.WaitForExit(55000)){throw 'Alloy plate timed out'}
$png=[IO.File]::ReadAllBytes($out)
if($png.Length -lt 215000 -or $png[18]*256+$png[19] -ne $i.w -or $png[22]*256+$png[23] -ne $i.h){throw 'Alloy plate invalid'}
[IO.File]::WriteAllBytes($dest,$png)
Write-Output $dest
