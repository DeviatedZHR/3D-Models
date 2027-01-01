$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$edge="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$page=Join-Path "$w/Temp" 'card.html'
$p=Join-Path "$w/Delivery" '基石少女-V54-A1-面料实渲对照.png'
foreach($factor in ('1','0.4')){
 if($factor -eq '0.4'){$p="$w/Temp/qa.png"}
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$factor),'--window-size=1480,2190','--virtual-time-budget=1500',('--user-data-dir="'+$w+'/Temp/printCheck"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
 $job=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru
 $job.WaitForExit(30000);Get-Item -LiteralPath $p|Select-Object Name,Length
}
