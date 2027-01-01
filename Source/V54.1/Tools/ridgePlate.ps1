function Write-RidgeShot([string]$fn,[int]$wd,[int]$ht) {
$w='D:/model/V54.1'
$page=Join-Path $w ('Temp/'+$fn+'.html')
$p=Join-Path $w ('Temp/'+$fn+'.png')
$flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1',('--window-size='+$wd+','+$ht),'--virtual-time-budget=1800',('--user-data-dir="'+$w+'/Temp/ridgeEdge'+$PID+'"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
$job=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -WindowStyle Hidden -ArgumentList $flags -PassThru
if(!$job.WaitForExit(24000)){throw 'timeout'}
Get-Item $p|Select-Object Name,Length
}

Write-RidgeShot ridgePlate 1140 2780
Write-RidgeShot ridgeSmall 570 1390



