$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$dir=Split-Path -Parent $PSScriptRoot
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$work=Join-Path $dir 'Temp'
$meta=Get-Content -LiteralPath (Join-Path $work 'section525.json') -Raw -Encoding utf8 | ConvertFrom-Json
$out=Join-Path $work ('section525-'+[guid]::NewGuid().ToString('N')+'.png')
$page=Join-Path $work 'section525.html'
$log=Join-Path $work 'section525.edge.log'
$flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\SectionProfile"'),'--virtual-time-budget=3000',('--window-size='+$meta.width+','+$meta.height),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
if(!$p.WaitForExit(45000)){throw 'Section render timeout'}
Start-Sleep -Milliseconds 250
$data=[IO.File]::ReadAllBytes($out)
if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $meta.width -or ($data[22]*256+$data[23]) -ne $meta.height){throw 'Unexpected image dimensions'}
$dest=Join-Path $work 'section525-test.png'
if(!$meta.test){$dest=Join-Path $dir 'Delivery\基石少女-V52.5-胸扣剖面.png'}
[IO.File]::WriteAllBytes($dest,$data)
Write-Output $dest
