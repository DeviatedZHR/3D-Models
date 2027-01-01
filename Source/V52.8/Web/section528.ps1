$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$dir=Split-Path -Parent $PSScriptRoot
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$work=Join-Path $dir 'Temp'
$jobs=Get-Content -LiteralPath (Join-Path $work 'section-jobs.json') -Raw -Encoding utf8 | ConvertFrom-Json
& python -B -X utf8 (Join-Path $PSScriptRoot 'section_metal.py')
if ($LASTEXITCODE -ne 0){throw 'Failed to derive metal profiles'}
$extra = Get-Content -LiteralPath (Join-Path $work 'section-metal-job.json') -Raw -Encoding utf8 | ConvertFrom-Json
$jobs = @($jobs) + @($extra)
foreach($meta in $jobs) {
  $tag='section-'+$meta.tag
  $out=Join-Path $work ($tag+'-'+[guid]::NewGuid().ToString('N')+'.png')
  $page=Join-Path $work ($tag+'.html')
  $log=Join-Path $work ($tag+'.edge.log')
  $flags=@('--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=1',('--user-data-dir="'+$work+'\section-profile"'),'--virtual-time-budget=3000',('--window-size='+$meta.width+','+$meta.height),('--screenshot="'+$out+'"'),([uri]$page).AbsoluteUri)
  $p=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardError $log
  if(!$p.WaitForExit(60000)){throw 'Section render timeout'}
  Start-Sleep -Milliseconds 250
  $data=[IO.File]::ReadAllBytes($out)
  if(($data[16]*16777216+$data[17]*65536+$data[18]*256+$data[19]) -ne $meta.width -or ($data[22]*256+$data[23]) -ne $meta.height -or $data.Length -lt 250000){throw 'Unexpected section output'}
  $dest=Join-Path $work ($tag+'-test.png')
  if(!$meta.test){
    $name=if($meta.tag -eq 'fit'){'弧度剖面'}elseif($meta.tag -eq 'style'){'厚度剖面'}else{'侧影与曲率'}
    $dest=Join-Path $dir ('Delivery\基石少女-V52.8-'+$name+'.png')
  }
  [IO.File]::WriteAllBytes($dest,$data)
  Write-Output $dest
}

