param([string]$basename="smoke",[string]$page="view",[string]$wh="1080,810",[string]$fragment="")
$ErrorActionPreference="Stop"
$ed="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$profile=Join-Path $PSScriptRoot 'edge-test'
$url=([Uri](Join-Path $PSScriptRoot "$page.html")).AbsoluteUri + $fragment
$out=Join-Path $PSScriptRoot "$basename.png"
$argsEdge=@('--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-sync','--disable-extensions','--disable-component-update','--disable-domain-reliability','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','"--host-resolver-rules=MAP * ~NOTFOUND"','--force-device-scale-factor=1','--hide-scrollbars','--virtual-time-budget=35000','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader',"--user-data-dir=$profile","--window-size=$wh","--screenshot=$out",$url)
$proc=Start-Process -FilePath $ed -WindowStyle Hidden -ArgumentList $argsEdge -Wait -PassThru -RedirectStandardError "$PSScriptRoot/$basename.log"
Write-Output $proc.ExitCode
Get-Content "$PSScriptRoot/$basename.log" -Tail 8
