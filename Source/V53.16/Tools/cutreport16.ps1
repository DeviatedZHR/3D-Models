param([switch]$TestMode)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$outDir=if($TestMode){$work}else{(Resolve-Path (Join-Path $PSScriptRoot '../Delivery')).Path}
$browser='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$build=Join-Path $PSScriptRoot 'cutreport16.py'
if ($TestMode){python -B $build test}else{python -B $build}
if($LASTEXITCODE -ne 0){throw "Chart setup failed"}
foreach($name in @('04-胸腹腰部剖面.png','05-外衣间距与拉伸.png')){
 $page=Join-Path $work ('cutPrint'+$name.Substring(0,2)+'.html')
 $out=Join-Path $outDir $name
 $profile=Join-Path $work 'cutPrintProfile15'
 $arg=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--window-size=1440,1940','--force-device-scale-factor=1','--run-all-compositor-stages-before-draw','--virtual-time-budget=1600',('--user-data-dir="'+$profile+'"'),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
 $p=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $arg -PassThru
 if(!$p.WaitForExit(30000)){throw "Browser timeout"}
 Get-Item -LiteralPath $out | Select-Object Name,Length
}
