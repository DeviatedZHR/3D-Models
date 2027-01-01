$w=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$items=Get-ChildItem "$w/../V54/Delivery" -Filter "*.png"|Sort-Object Name
$html='<meta charset="utf-8"><style>body{margin:0;background:#aaa}img{width:660px;vertical-align:top;margin:1px}</style>'
foreach ($item in $items){$html+='<img src="../../V54/Delivery/'+$item.Name+'">'}
$page=Join-Path "$w/Temp" 'proof54.html'
Set-Content $page $html -Encoding utf8
$p=Join-Path "$w/Temp" 'proof54.png'
$flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1','--window-size=672,1150','--virtual-time-budget=1500',('--user-data-dir="'+$w+'/Temp/printCheck"'),('--screenshot="'+$p+'"'),([uri]$page).AbsoluteUri)
$job=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -WindowStyle Hidden -ArgumentList $flags -PassThru
$job.WaitForExit(30000)
