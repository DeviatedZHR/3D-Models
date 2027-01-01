param([switch]$Demo,[switch]$Screens)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$folder=Join-Path $root 'Temp/Web'
$exe='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
if(-not (Test-Path -LiteralPath $exe)){throw 'Install Edge or use pack.py --check for image validation.'}
$opts=@('-B','-X','utf8',"$PSScriptRoot\pack.py",'--qa')
if($Demo){$opts+='--demo'}else{$opts+='--check'}
if($Screens){$opts+='--screens'}
& python @opts
if($LASTEXITCODE){throw 'Web bundle check failed'}
function Invoke-Trial521Preview([string]$Page,[int]$Width=1540,[int]$Height=1020) {
 $target=Join-Path $folder "$Page.dump"
 $source=(Resolve-Path -LiteralPath "$folder\$Page.html").Path
 $uri=([uri]$source).AbsoluteUri
 $flags=@('--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars',('--user-data-dir="'+$folder+'\CheckProfile"'),"--window-size=$Width,$Height",'--force-device-scale-factor=1','--virtual-time-budget=30000')
 if ($Page -eq 'test'){$flags+='--dump-dom'}else{$flags+=('--screenshot="'+$folder+'\'+$Page+'.png"')}
 $flags+=$uri
 $proc=Start-Process -FilePath $exe -ArgumentList $flags -RedirectStandardOutput $target -RedirectStandardError "$folder\$Page.log" -WindowStyle Hidden -PassThru
 if(!$proc.WaitForExit(90000)){throw 'Layout check timed out'}
 Start-Sleep -Milliseconds 600
 if ($Page -eq 'test'){
  $r=[System.IO.File]::ReadAllText($target)
  Write-Output $r.Substring([Math]::Max(0,$r.Length-275))
  if(-not $r.Contains('PASS 72 plates')){throw 'Interactive check failed'}
 }
}
Invoke-Trial521Preview -Page test
if($Screens){
 foreach ($k in @('desktop','collar','refs','dress','layers','slider')){Invoke-Trial521Preview -Page $k}
 foreach ($k in @('phone','phone_wipe','phone_dress')){Invoke-Trial521Preview -Page $k -Width 500 -Height 1050}
}


