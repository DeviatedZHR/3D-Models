param(
 [Parameter(Mandatory=$true)][ValidateSet('K1','K2','K3')][string]$Pick,
 [ValidateSet('all','size','fit','full')][string]$Only='all',
 [switch]$Draft,
 [switch]$Preview
)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$work=Join-Path $root 'Temp'
$pageScript=Join-Path $PSScriptRoot 'plates.py'
$params=@('-B','-X','utf8',$pageScript,'--only',$Only,'--pick',$Pick)
$manifest='plates.json'
if($Draft -and $Preview){throw 'Use only one preview mode at a time.'}
if($Draft){$params+='--draft';$manifest='plates-draft.json'}
if($Preview){$params+='--preview';$manifest='plates-preview.json'}
& python @params
if($LASTEXITCODE -ne 0){throw 'Comparison sheet assembly failed.'}
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$items=Get-Content -LiteralPath (Join-Path $work $manifest) -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($i in $items) {
  $dest=Join-Path $root ('Delivery\'+$i.name)
  if($Draft -or $Preview){$dest=Join-Path $work ($i.tag+'.png')}
  $out=Join-Path $work ($i.tag+'-'+[guid]::NewGuid().ToString('N')+'.png')
  $page=Join-Path $work ($i.tag+'.html')
  $log=Join-Path $work ($i.tag+'.edge.log')
  $flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\platesProfile"'),'--virtual-time-budget=10000',('--window-size='+$i.w+','+$i.h),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
  $p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
  if(!$p.WaitForExit(90000)){throw 'Timed out waiting for browser layout.'}
  $data=[IO.File]::ReadAllBytes($out)
  if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $i.w -or ($data[22]*256+$data[23]) -ne $i.h -or $data.Length -lt 200000){throw 'Invalid plate dimensions or blank plate.'}
  [IO.File]::WriteAllBytes($dest,$data)
  Write-Output $dest
}
