param([switch]$Publish,[switch]$Reuse)
$ErrorActionPreference='Stop'
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
if(!$Reuse) {& python -B -X utf8 (Join-Path $PSScriptRoot 'guide533.py')
 if($LASTEXITCODE -ne 0){throw 'Geometry reading failed.'}}
$page=Join-Path $work 'guide533.html'
$scale=if($Publish){'1'}else{'0.5'}
$apps=@("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Google\Chrome\Application\chrome.exe")
$browser=$apps | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
if(!$browser){throw 'Edge or Chrome not found.'}
$token=[guid]::NewGuid().ToString('N')
$out=Join-Path $work ('guide533_'+$token+'.png')
$profile=Join-Path $work 'guide533Edge'
$browserArgs=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars',('--force-device-scale-factor='+$scale),('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=2500','--window-size=2384,2448',('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $browserArgs -PassThru
if(!$p.WaitForExit(50000)){throw 'Timed out rendering board.'}
for($i=0;$i -lt 50 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}
if(!(Test-Path -LiteralPath $out)){throw 'Screenshot not found.'}
if($Publish){
 Copy-Item -LiteralPath $out -Destination (Join-Path $work '../Delivery/基石少女-V53.3-裙摆与袖线.png') -Force
}else{Copy-Item -LiteralPath $out -Destination (Join-Path $work 'guideDraft.png') -Force}

