$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$items=Get-ChildItem "$w/Delivery" -Filter '0*.png'|Sort-Object Name
$html='<meta charset="utf-8"><style>body{margin:0;background:#aaa}img{width:310px;vertical-align:top;margin:1px}</style>'
foreach ($item in $items){$html+='<img src="../Delivery/'+$item.Name+'">'}
$page=Join-Path "$w/Temp" 'proof16.html'
Set-Content $page $html -Encoding utf8
$p=Join-Path "$w/Temp" 'proof16.png'
$flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1','--window-size=1250,1160','--virtual-time-budget=1500',('--user-data-dir="'+$w+'/Temp/printCheck"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
$job=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -WindowStyle Hidden -ArgumentList $flags -PassThru
$job.WaitForExit(30000)
