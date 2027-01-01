$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$dir=Join-Path $root 'Temp'
$exe='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
foreach($kind in @('Coat','Dress','Sleeve')){
 $file=Join-Path $dir "mask-$kind.html"
 (Get-Content "$PSScriptRoot/pattern.html" -Raw -Encoding utf8).Replace('___',$kind) | Set-Content -LiteralPath $file -Encoding utf8NoBOM
 $opts=@('--headless=new','--no-first-run','--disable-background-networking','--disable-extensions','--disable-gpu','--no-default-browser-check',('--user-data-dir="'+$dir+'\EdgePattern"'),'--virtual-time-budget=3000','--dump-dom',([uri]$file).AbsoluteUri)
 $out="$dir/mask-$kind.dump"
 $p=Start-Process -FilePath $exe -WindowStyle Hidden -ArgumentList $opts -PassThru -RedirectStandardOutput $out -RedirectStandardError "$dir/edges.log"
 if(!$p.WaitForExit(45000)){throw 'timeout'}
 Start-Sleep -Milliseconds 460
 $m=[regex]::Match([IO.File]::ReadAllText($out),'<body>data:image/png;base64,([A-Za-z0-9+/=]+)\s*</body>')
 if(!$m.Success){throw 'empty mask'}
 [IO.File]::WriteAllBytes("$root/Materials/$kind.png",[Convert]::FromBase64String($m.Groups[1].Value))
}
