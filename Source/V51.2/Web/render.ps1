param([string]$Mode="board")
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$folder=Join-Path $root 'Temp'
$exe='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
function Invoke-LayoutTest([string]$key, [string[]]$opts, [int]$width=1550,[int]$height=1024){
 $source=(Resolve-Path -LiteralPath "$folder\$key.html").Path
 $uri=([uri]$source).AbsoluteUri
 $target="$folder\$key.dump"
 $flags=@('--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars',('--user-data-dir="'+$folder+'\EdgeQA"'),"--window-size=$width,$height",'--force-device-scale-factor=1','--virtual-time-budget=7500') + $opts + @($uri)
 $a=Start-Process -FilePath $exe -ArgumentList $flags -RedirectStandardOutput $target -RedirectStandardError "$folder\$key.log" -WindowStyle Hidden -PassThru
 if(!$a.WaitForExit(60000)){throw 'Layout test timed out'}
 Start-Sleep -Milliseconds 550
 return $target
}
if($Mode -eq 'board'){
 python -B -X utf8 "$PSScriptRoot\pack.py" board
 foreach($k in @('coat','form')){
  $path=Invoke-LayoutTest $k @('--dump-dom')
  $r=[System.IO.File]::ReadAllText($path)
  $res=[regex]::Match($r,'<body>data:image/png;base64,([A-Za-z0-9+/=]+)</body>')
  if(!$res.Success){Write-Output $r.Substring(0,[Math]::Min(130,$r.Length));throw 'Diagram export failed'}
  $title=if($k -eq 'coat'){'试衣与腰线'}else{'灰模与髋位'}
  $p=Join-Path $root "Delivery\基石少女-V51.2-$title.png"
  [IO.File]::WriteAllBytes($p,[Convert]::FromBase64String($res.Groups[1].Value))
  Get-Item -LiteralPath $p | Select-Object Name,Length
 }
}elseif($Mode -eq 'check'){
 $path=Invoke-LayoutTest 'test' @('--dump-dom')
 $r=[System.IO.File]::ReadAllText($path)
 Write-Output $r.Substring([Math]::Max(0,$r.Length-220))
 if(-not $r.Contains('PASS 144 panels')){throw 'QA failed'}
}else{
 $width=if($Mode -eq 'phone'){412}else{1600}
 $path=Invoke-LayoutTest $Mode @(('--screenshot="'+$folder+'\'+$Mode+'.png"')) $width 1030
}
