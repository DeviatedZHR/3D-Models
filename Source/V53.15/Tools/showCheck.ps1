param([string]$views="film,check",[string]$scale="0.52",[switch]$Trial)
$ErrorActionPreference='Stop'
$work=(Resolve-Path (Join-Path $PSScriptRoot '../Temp')).Path
$page=Join-Path $work 'showPage.html'
if ($Trial) {$page=Join-Path $work 'showTrial.html'}
$debug=Join-Path $work 'showCheck.html'
$browser="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$js='<script>const q=document.querySelector("#ks12show").shadowRoot,t=location.hash.substring(1);function click(s){q.querySelector(s).click()} if(t=="eight"||t=="mini"){click("#tabs button[value=eight]");if(t=="eight")click("#modes button[value=w]");if(t=="mini"){click("#modes button[value=g]");click("#atlas")}}if(t=="check"||t=="leg"){click("#tabs button[value=check]");if(t=="leg")click("#zones button[value=''2'']")}if(t=="inner"){click("#tabs button[value=eight]");click("#modes button[value=i]")}if(t=="torso"){click("#upper");click("#jump button[value=''171'']")}if(t=="studio"){click("#tabs button[value=eight]");click("#modes button[value=t]")}if(t=="coat"){click("#outer");click("#jump button[value=''37'']")}if(t=="coatbone"){click("#outer");click("#jump button[value=''37'']");click("#skeleton")}if(t=="video"){click("#jump button[value=''37'']");click("#pair");click("#skeleton");click("#play");setTimeout(()=>click("#play"),750)}</script>'
[IO.File]::WriteAllText($debug,([IO.File]::ReadAllText($page)+$js),[Text.UTF8Encoding]::new($false))
foreach($view in ($views -split ',')){
 $out=Join-Path $work ('show'+$view+'.png')
 $profile=Join-Path $work 'showProfile'
 $dim="--window-size=1230,1780"
 $argsList=@('--headless=new','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--hide-scrollbars',('--force-device-scale-factor='+$scale),('--user-data-dir="'+$profile+'"'),'--run-all-compositor-stages-before-draw','--virtual-time-budget=1800',$dim,('--screenshot="'+$out+'"'),(([uri]$debug).AbsoluteUri+'#'+$view))
 $proc=Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $argsList -PassThru
 if(!$proc.WaitForExit(40000)){throw "Edge timed out"}
 for($i=0;$i -lt 70 -and !(Test-Path -LiteralPath $out);$i++){Start-Sleep -Milliseconds 150}
 Get-Item -LiteralPath $out|Select-Object Name,Length
}
