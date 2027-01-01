$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work "sheet.html"
$out=Join-Path $work "sheet.png"
$p=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\sheetbrowser"'),'--virtual-time-budget=1500',('--window-size=1800,1260'),('--screenshot="'+$out+'"'),(([uri]$page).AbsoluteUri)) -PassThru
$p.WaitForExit(35000);for($i=0;$i -lt 75 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 250}; Start-Sleep -Milliseconds 450;Get-Item -LiteralPath $out|Select-Object Name,Length
