$ErrorActionPreference='Stop'
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $PSScriptRoot 'close53.html'
$apps=@("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Google\Chrome\Application\chrome.exe")
$browser=$apps | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
if(!$browser){throw 'Edge or Chrome not found.'}
$token=[guid]::NewGuid().ToString('N')
$out=Join-Path $work ('Close53_'+$token+'.png')
$profile=Join-Path $work 'Close53Edge'
$browserArgs=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=2500','--window-size=2000,1480',('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $browserArgs -PassThru
if(!$p.WaitForExit(50000)){throw 'Timed out rendering board.'}
for($i=0;$i -lt 50 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}
if(!(Test-Path -LiteralPath $out)){throw 'Screenshot not found.'}
Copy-Item -LiteralPath $out -Destination (Join-Path $work '../Delivery/基石少女-V53-白领与裙褶.png') -Force
