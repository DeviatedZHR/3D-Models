$root=(Resolve-Path "$PSScriptRoot/..").Path
$page=Join-Path $root 'Temp/cloth541plate.html'
foreach($scale in '0.4','1'){
 $out=if($scale -eq '1'){Join-Path $root 'Review/cloth541-UV.png'}else{Join-Path $root 'Temp/cloth541plate.png'}
 $flags=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--hide-scrollbars',('--force-device-scale-factor='+$scale),'--window-size=1400,2370','--virtual-time-budget=1500',('--user-data-dir="'+$root+'/Temp/clothEdge"'),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
 $proc=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -ArgumentList $flags -PassThru -WindowStyle Hidden
 $proc.WaitForExit(20000)
}

