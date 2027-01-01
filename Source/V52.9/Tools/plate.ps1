$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$out=Join-Path $work 'plate.png'
$page=Join-Path $work 'board.html'
$p=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\platecheck"'),'--virtual-time-budget=1800',('--window-size=1740,1234'),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri) -PassThru
$p.WaitForExit(40000);Get-Item -LiteralPath $out|Select-Object Name,Length
