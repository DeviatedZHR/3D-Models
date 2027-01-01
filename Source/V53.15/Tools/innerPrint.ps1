param([int]$Height=2178)
$ErrorActionPreference='Stop'
$Root=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$items=@('Print','Page','Light')
foreach($it in $items){
 $dest=(Join-Path $Root ('Temp/inner'+$it+'.png'))
 $src=(Join-Path $Root ('Temp/inner'+$it+'.html'))
 if($it -eq 'Print'){$dest=(Join-Path $Root 'Delivery/06-内搭裁边与后领.png');$dim="--window-size=1400,$Height";$scale="--force-device-scale-factor=1"}else{
  $dim="--window-size=1180,1490";$scale="--force-device-scale-factor=0.58"
  $h='<!doctype html><meta charset="utf-8"><body style="background:#eef3f6;margin:18px">'+(Get-Content -Raw -Encoding UTF8 (Join-Path $Root 'Tools/inner15.html'))
  if($it -eq 'Light'){$h+='<script>const sh=document.getElementById("whiteC1").shadowRoot;sh.querySelector("#cycle").click();setTimeout(()=>sh.querySelector("#cycle").click(),700)</script>'}
  [IO.File]::WriteAllText($src,$h,[Text.UTF8Encoding]::new($false))
 }
 $argsList=@('--headless=new','--disable-gpu','--no-first-run','--disable-extensions','--no-default-browser-check','--disable-background-networking','--hide-scrollbars',$scale,$dim,'--virtual-time-budget=1800',('--user-data-dir='+$Root+'\Temp\innerBrowser'),('--screenshot='+$dest),([uri]$src).AbsoluteUri)
 $q=Start-Process -FilePath 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' -WindowStyle Hidden -ArgumentList $argsList -PassThru
 if(!$q.WaitForExit(18000)){throw "Edge timed out"}
 Get-Item -LiteralPath $dest|Select-Object Name,Length
}

