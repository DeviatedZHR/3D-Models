param([string]$names="check,0,2,3,6")
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work "interactive-test.html"
foreach($k in ($names -split ',')){
 $out=Join-Path $work "check-$k.png"
 $p=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=0.8',('--user-data-dir="'+$work+'\viewcheck"'),'--virtual-time-budget=1800',('--window-size=1500,1090'),('--screenshot="'+$out+'"'),(([uri]$page).AbsoluteUri+'#'+$k)) -PassThru
 $p.WaitForExit(40000);Get-Item -LiteralPath $out|Select-Object Name,Length
}
