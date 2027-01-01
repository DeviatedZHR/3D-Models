param([string]$names="wear,anim,slice,screen,info,body")
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work "interactive-test.html"
foreach($k in ($names -split ',')){
 $out=Join-Path $work "check-$k.png"
 $p=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=0.82',('--user-data-dir="'+$work+'\viewcheck"'),'--virtual-time-budget=1800',('--window-size=1220,1060'),('--screenshot="'+$out+'"'),(([uri]$page).AbsoluteUri+'#'+$k)) -PassThru
 $p.WaitForExit(40000);Get-Item -LiteralPath $out|Select-Object Name,Length
}
