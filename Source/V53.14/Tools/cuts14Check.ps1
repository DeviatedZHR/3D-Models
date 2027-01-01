param([string]$views="board,fit,film,cut,rig,audit",[string]$scale="0.62")
$ErrorActionPreference='Stop'
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work 'cutReview14.html'
$browser="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
foreach($view in ($views -split ',')){
 $out=Join-Path $work ('cutshot_'+$view+'_'+$scale+'.png')
 $profile=Join-Path $work 'cuts14Check'
 $dim=if($view -eq "board"){"--window-size=1310,1580"}else{"--window-size=1310,1580"}
 $argsList=@('--headless=new','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars',('--force-device-scale-factor='+$scale),('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=3200',$dim,('--screenshot="'+$out+'"'),(([uri]$page).AbsoluteUri+'#'+$view))
 $proc=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $argsList -PassThru
 if(!$proc.WaitForExit(40000)){throw "Edge timed out"}
 for($i=0;$i -lt 70 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}
 Get-Item -LiteralPath $out|Select-Object Name,Length
}
