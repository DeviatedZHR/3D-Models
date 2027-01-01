param(
  [switch]$Draft,
  [ValidateSet('detail','full','all')][string]$Only='all'
)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$work=Join-Path $root 'Temp'
$pageScript=Join-Path $PSScriptRoot 'plates.py'
$params=@('-B','-X','utf8',$pageScript,'--only',$Only)
$manifest='plates.json'
if ($Draft) {
  $params+='--draft'
  $manifest='plates-draft.json'
}
& python @params
if($LASTEXITCODE -ne 0) {throw 'Contact sheet assembly failed'}
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$items=Get-Content -LiteralPath (Join-Path $work $manifest) -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($i in $items) {
  $dest=Join-Path $root ('Delivery\'+$i.name)
  if ($Draft){$dest=Join-Path $work ($i.tag+'.png')}
  $out=Join-Path $work ($i.tag+'-'+[guid]::NewGuid().ToString('N')+'.png')
  $page=Join-Path $work ($i.tag+'.html')
  $log=Join-Path $work ($i.tag+'.edge.log')
  $flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\PlatesProfile"'),'--virtual-time-budget=10000',('--window-size='+$i.w+','+$i.h),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
  $p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
  if(!$p.WaitForExit(60000)){throw 'Timeout'}
  $data=[IO.File]::ReadAllBytes($out)
  if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $i.w -or ($data[22]*256+$data[23]) -ne $i.h -or $data.Length -lt 200000) {throw 'Invalid plate dimensions or blank plate'}
  [IO.File]::WriteAllBytes($dest,$data)
  Write-Output $dest
}
