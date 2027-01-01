param([string]$Job,[Parameter(ValueFromRemainingArguments=$true)][string[]]$Files)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$dir=Join-Path $root 'Temp'
$exe='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$jobs=if($Job -eq 'all'){@('layers-0','layers-35','layers-180','overview','detail')}else{@($Job)}
foreach($key in $jobs) {
 python -B -X utf8 "$PSScriptRoot/boards.py" $key @Files
 if($LASTEXITCODE){throw 'missing data'}
 $file=Join-Path $dir "$key.html"
 $opts=@('--headless=new','--no-first-run','--disable-background-networking','--disable-extensions','--disable-gpu','--no-default-browser-check',('--user-data-dir="'+$dir+'\EdgePattern"'),'--virtual-time-budget=5000','--dump-dom',([uri]$file).AbsoluteUri)
 $out="$dir/$key.dump"
 $p=Start-Process -FilePath $exe -WindowStyle Hidden -ArgumentList $opts -PassThru -RedirectStandardOutput $out -RedirectStandardError "$dir/edges.log"
 if(!$p.WaitForExit(50000)){throw 'timeout'}
 Start-Sleep -Milliseconds 700
 $r=[IO.File]::ReadAllText($out)
 $m=[regex]::Match($r,'<body>data:image/(webp|png);base64,([A-Za-z0-9+/=]+)\s*</body>')
 if(!$m.Success){Write-Host $r.Substring(0,[math]::Min(200,$r.Length));throw 'empty output'}
 $path=if($key -eq 'overview'){"$root/Delivery/基石少女-V52-四人服装对照.png"}elseif($key -eq 'detail'){"$root/Delivery/基石少女-V52-衣层与织纹.png"}elseif($key.StartsWith('layers-')){"$root/Review/$key.webp"}else{"$dir/$key.png"}
 [IO.File]::WriteAllBytes($path,[Convert]::FromBase64String($m.Groups[2].Value))
 Get-Item -LiteralPath $path|Select-Object Name,Length
}
