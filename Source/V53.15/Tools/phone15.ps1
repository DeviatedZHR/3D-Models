$ErrorActionPreference='Stop'
$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$edge="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$items=Get-Content -Encoding UTF8 -Raw "$w/Temp/phone.json"|ConvertFrom-Json
foreach($item in $items){
 $page=Join-Path "$w/Temp" ('phone'+$item.id+'.html')
 $p=Join-Path "$w/Delivery" $item.name
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1',('--window-size=1360,'+$item.height),'--virtual-time-budget=1500',('--user-data-dir="'+$w+'/Temp/printCheck"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
 $job=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru
 if(!$job.WaitForExit(30000)){throw "Edge timed out"}
 Get-Item -LiteralPath $p|Select-Object Name,Length
}
