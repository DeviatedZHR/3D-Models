$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$temp=Join-Path $root 'Temp'
$edge='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$jobs=[ordered]@{'test'=''; 'desktop'=''; 'phone'='';'overview'='全身试衣';'form'='灰模对照';'dress'='白裙对照';'coat'='穿衣与肩颈';'cut'='衣层剖面'}
python -B -X utf8 "$PSScriptRoot/pack.py" --qa
if($LASTEXITCODE){throw 'pack failed'}
foreach($page in $jobs.keys){
 $html=(Resolve-Path -LiteralPath "$temp/$page.html").Path
 $payload=Join-Path $temp "$page.dump"
 $flags=@('--headless=new','--no-first-run','--disable-extensions','--disable-gpu','--disable-background-networking','--no-default-browser-check','--hide-scrollbars',('--user-data-dir="'+$temp+'\Profile522"'),'--virtual-time-budget=30000')
 if($page -in 'desktop','phone'){
  $sz=if($page -eq 'desktop'){'1500,1000'}else{'390,1080'}
  $flags+=@("--window-size=$sz",('--screenshot="'+$temp+'\'+$page+'.png"'))
 }else{$flags+='--dump-dom'}
 $flags+=([uri]$html).AbsoluteUri
 $p=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardOutput $payload -RedirectStandardError "$temp/$page.edge.log"
 if(!$p.WaitForExit(110000)){throw 'timeout'}
 Start-Sleep -Milliseconds 500
 if($page -in 'desktop','phone'){continue}
 $r=[IO.File]::ReadAllText($payload)
 if($page -eq 'test'){
  Write-Output $r.Substring([Math]::Max(0,$r.length-230))
  if(!$r.Contains('PASS 132 plates')){throw 'qa fail'}
 }else{
  $m=[regex]::Match($r,'<body>data:image/png;base64,([A-Za-z0-9+/=]+)\s*</body>')
  if(!$m.Success){Write-Output $r.Substring([Math]::Max(0,$r.length-320));throw "invalid $page"}
  $out="$root/Delivery/基石少女-V52.2-"+$jobs[$page]+'.png'
  [IO.File]::WriteAllBytes($out,[Convert]::FromBase64String($m.Groups[1].Value))
  Get-Item -LiteralPath $out |Select-Object Name,Length
 }
}

