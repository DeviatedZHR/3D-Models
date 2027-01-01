$ErrorActionPreference='Stop'
$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$edge="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$page=Join-Path "$w/Temp" "inner16page.html"
foreach($scale in @(1,0.47)){
 $p=if($scale -eq 1){"$w/Delivery/01-内搭前后袖窿.png"}else{"$w/Temp/inner16preview.png"}
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$scale),'--window-size=1360,2275','--virtual-time-budget=1100',('--user-data-dir="'+$w+'/Temp/innerPrint"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
 $job=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru
 if(!$job.WaitForExit(30000)){throw "Edge timed out"}
 Get-Item -LiteralPath $p|Select-Object Name,Length
}
