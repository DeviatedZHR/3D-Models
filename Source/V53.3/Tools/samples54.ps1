param([switch]$Publish, [switch]$Draft)
$ErrorActionPreference='Stop'
$work=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Temp')).Path
$markup = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'samples54.html'), [Text.Encoding]::UTF8)
$page=Join-Path $work 'samples54.html'
$suffix=''
if($Draft){$suffix='_draft'}
foreach ($fabric in @('SnowSatin','CobaltTwill')){
  foreach ($view in @('field','macro')){
    $k=$fabric+'_'+$view
    $f=Join-Path $work ('samples54_'+$k+$suffix+'.png')
    $markup=$markup.Replace(('__'+$k+'__'), [Convert]::ToBase64String([IO.File]::ReadAllBytes($f)))
  }
}
[IO.File]::WriteAllText($page,$markup,[Text.Encoding]::UTF8)
$apps=@("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Google\Chrome\Application\chrome.exe")
$browser=$apps | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
if(!$browser){throw 'Edge or Chrome not found.'}
$token=[guid]::NewGuid().ToString('N')
$out=Join-Path $work ('samples54_'+$token+'.png')
$profile=Join-Path $work 'samples54Edge'
$browserArgs=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=2500','--window-size=2200,1700',('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
$p=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $browserArgs -PassThru
if(!$p.WaitForExit(50000)){throw 'Timed out rendering board.'}
for($i=0;$i -lt 50 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}

if(!(Test-Path -LiteralPath $out)){throw 'Screenshot not found.'}
Add-Type -AssemblyName System.Drawing
$im=[Drawing.Image]::FromFile($out)
try{
  if($im.Width -ne 2200 -or $im.Height -ne 1700){ throw 'Dimension mismatch' }
} finally { $im.Dispose() }
Copy-Item -LiteralPath $out -Destination (Join-Path $work 'samples54_plate.png') -Force
if ($Publish -and !$Draft){
  $deliver=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Delivery')).Path
  $filename=Join-Path $deliver '基石少女-V54-M1-织物试样.png'
  Copy-Item -LiteralPath $out -Destination $filename -Force
  Get-Item -LiteralPath $filename
}

