$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$dir=Split-Path -Parent $PSScriptRoot
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$work=Join-Path $dir 'Temp'
$jobs=Get-Content -LiteralPath (Join-Path $work 'slice-jobs.json') -Raw -Encoding utf8 | ConvertFrom-Json
foreach($meta in $jobs) {
  $tag='slice-'+$meta.tag
  $out=Join-Path $work ($tag+'-'+[guid]::NewGuid().ToString('N')+'.png')
  $page=Join-Path $work ($tag+'.html')
  $log=Join-Path $work ($tag+'.edge.log')
  $flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\slice-profile"'),'--virtual-time-budget=3000',('--window-size='+$meta.width+','+$meta.height),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
  $p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
  if(!$p.WaitForExit(60000)){throw 'Section render timeout'}
  Start-Sleep -Milliseconds 250
  $data=[IO.File]::ReadAllBytes($out)
  if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $meta.width -or ($data[22]*256+$data[23]) -ne $meta.height -or $data.Length -lt 250000){throw 'Unexpected section output'}
  $dest=Join-Path $work ($tag+'-test.png')
  if(!$meta.test){
    $name=if($meta.tag -eq 'fit'){'贴合'}else{'造型'}
    $dest=Join-Path $dir ('Delivery\基石少女-V52.7-'+$name+'剖面.png')
  }
  [IO.File]::WriteAllBytes($dest,$data)
  Write-Output $dest
}

