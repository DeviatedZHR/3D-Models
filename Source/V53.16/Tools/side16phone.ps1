$ErrorActionPreference='Stop'
$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$edge="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$page=Join-Path "$w/Temp" 'side16phone.html'
foreach($sc in '0.5','1'){
 $p=if($sc -eq '1'){Join-Path "$w/Delivery" '02-外衣后背与腰线.png'}else{Join-Path "$w/Temp" 'sideqa.png'}
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$sc),'--window-size=1400,2380','--virtual-time-budget=1500',('--user-data-dir="'+$w+'/Temp/sideEdge"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
 $job=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru
 if(!$job.WaitForExit(30000)){throw "Edge timed out"}
 Get-Item -LiteralPath $p|Select-Object Name,Length
}
