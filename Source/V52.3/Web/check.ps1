param([string[]]$Selection=@('quiz','pc','phone','sections','collars','layers','details','material','pose'))
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
$temp=Join-Path $root 'Temp'
$edge='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$names=@{collars='翻领俯视与近景';sections='翻领剖面';details='G2胸扣尺寸';pose='双姿态全身';material='G2材质';layers='G0体态与白裙'}
foreach($page in $Selection){
 $html=(Resolve-Path -LiteralPath "$temp/$page.html").Path
 $payload=Join-Path $temp "$page.dump"
 $flags=@('--headless=new','--no-first-run','--disable-extensions','--disable-gpu','--disable-background-networking','--no-default-browser-check','--hide-scrollbars',('--user-data-dir="'+$temp+'\Profile523"'),'--virtual-time-budget=40000')
 if($page -in 'pc','phone','compare','duo'){
  $sz=if($page -eq 'phone'){'600,1160'}else{'1540,1010'}
  $flags+=@("--window-size=$sz",('--screenshot="'+$temp+'\'+$page+'.png"'))
 }else{$flags+='--dump-dom'}
 $flags+=([uri]$html).AbsoluteUri
 $p=Start-Process -FilePath $edge -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardOutput $payload -RedirectStandardError "$temp/$page.edge.log"
 if(!$p.WaitForExit(110000)){throw 'timeout'}
 Start-Sleep -Milliseconds 570
 if($page -in 'pc','phone','compare','duo'){continue}
 $r=[IO.File]::ReadAllText($payload)
 if($page -eq 'quiz'){
  Write-Output $r.Substring([Math]::Max(0,$r.length-136))
  if(!$r.Contains('PASS 206')){throw 'layout test failed'}
 }else{
  $m=[regex]::Match($r,'<body>data:image/png;base64,([A-Za-z0-9+/=]+)\s*</body>')
  if(!$m.Success){Write-Output $r.Substring([Math]::Max(0,$r.length-320));throw "invalid $page"}
  $out=if($page.StartsWith('small')){"$temp/$page.png"}else{"$root/Delivery/基石少女-V52.3-"+$names[$page]+'.png'}
  [IO.File]::WriteAllBytes($out,[Convert]::FromBase64String($m.Groups[1].Value))
  Get-Item -LiteralPath $out |Select-Object Name,Length
 }
}