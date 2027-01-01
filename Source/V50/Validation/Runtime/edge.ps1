param([string]$Url, [string]$Profile, [string]$Edge)
$ErrorActionPreference='Stop'
if (-not $Url.StartsWith('http://127.0.0.1:')) {throw 'Only loopback tests allowed'}
$argsForEdge = @('--headless=new','--use-angle=d3d11','--disable-extensions','--disable-background-networking','--no-first-run','--no-default-browser-check','--enable-precise-memory-info','--hide-scrollbars',('--user-data-dir="'+$Profile+'"'),'--dump-dom','--window-size=1280,900','--no-proxy-server',$Url)
$proc=Start-Process -FilePath $Edge -ArgumentList $argsForEdge -RedirectStandardOutput (Join-Path $Profile 'stdout.log') -RedirectStandardError (Join-Path $Profile 'stderr.log') -WindowStyle Hidden -PassThru
if(!$proc.WaitForExit(330000)){throw 'Edge verification timed out'}
$proc.WaitForExit()
Start-Sleep -Milliseconds 350
exit $proc.ExitCode
