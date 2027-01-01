$root=(Resolve-Path "$PSScriptRoot/..").Path
$page=Join-Path $root 'Temp/wirePlate.html'
foreach($scale in '0.4','1'){
 $out=if($scale -eq '1'){Join-Path $root 'Temp/wirePlate.png'}else{Join-Path $root 'Temp/wireThumb.png'}
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$scale),'--window-size=1550,2140','--virtual-time-budget=1500',('--user-data-dir="'+$root+'/Temp/wireEdge"'),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
 $proc=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -ArgumentList $flags -PassThru -WindowStyle Hidden
 $proc.WaitForExit(20000)
}
