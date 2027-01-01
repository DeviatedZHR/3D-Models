param([switch]$Test)
$ErrorActionPreference='Stop'
$work=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Temp')).Path
$program=Join-Path $PSScriptRoot 'board532.py'
$flag=@()
if($Test){$flag+='--test';$page=Join-Path $work 'trmBoardSample.html'}else{$page=Join-Path $work 'board532.html'}
& python -B -X utf8 $program @flag
if($LASTEXITCODE -ne 0){throw 'Could not verify study renders or measurements.'}
$apps=@("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Google\Chrome\Application\chrome.exe")
$browser=$apps | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
if(!$browser){throw 'Edge or Chrome not found.'}
$token=[guid]::NewGuid().ToString('N')
$out=Join-Path $work ('trmBoard_'+$token+'.png')
$profile=Join-Path $work 'trmBoardEdge'
$browserArgs=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=2500','--window-size=2240,1660',('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $browserArgs -PassThru
if(!$p.WaitForExit(50000)){throw 'Timed out rendering board.'}
for($i=0;$i -lt 50 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}
if(!(Test-Path -LiteralPath $out)){throw 'Screenshot not found.'}
& python -B -X utf8 $program @flag --publish $out
if($LASTEXITCODE -ne 0){throw 'Board integrity check failed.'}

