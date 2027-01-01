param([string]$fn,[int]$wd=1080,[int]$ht=700,[string]$mode='png',[string]$scale='1')
$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$page=Join-Path $w ('Temp/'+$fn+'.html')
$p=Join-Path $w ('Temp/'+$fn+'.png')
if($mode -eq 'delivery'){$p=Join-Path $w ('Delivery/'+$fn+'.png')}
$flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$scale),('--window-size='+$wd+','+$ht),'--virtual-time-budget=1800',('--user-data-dir="'+$w+'/Temp/peeking'+$PID+'"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
$job=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -WindowStyle Hidden -ArgumentList $flags -PassThru
if(!$job.WaitForExit(35000)){throw 'timeout'}
Get-Item $p|Select-Object Name,Length

