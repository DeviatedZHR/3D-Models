param([string]$names="11,3,12,8,0,10,9")
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work "interactive-test.html"
foreach($k in ($names -split ',')){
 $out=Join-Path $work "check-$k.png"
 $p=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=0.72',('--user-data-dir="'+$work+'\viewcheck'+$k+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=2500',('--window-size=1550,1230'),('--screenshot="'+$out+'"'),(([uri]$page).AbsoluteUri+'#'+$k)) -PassThru
 $p.WaitForExit(40000);for($i=0;$i -lt 75 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 250}; Start-Sleep -Milliseconds 450;Get-Item -LiteralPath $out|Select-Object Name,Length
}
