# Verify a generated offline page using a disposable Edge profile.
param([string]$Page='', [string]$Work='')
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=Split-Path -Parent $PSScriptRoot
if(!$Page) {
  $pages=@(Get-ChildItem -LiteralPath (Join-Path $root 'Delivery') -Filter '*V52.5*.html')
  if($pages.Count -ne 1) { throw 'Specify -Page with one generated V52.5 HTML file.' }
  $Page=$pages[0].FullName
}
if(!$Work) { $Work=Join-Path $root 'Temp\ViewerQA' }
$Page=(Resolve-Path -LiteralPath $Page).Path
$dir=New-Item -ItemType Directory -Path $Work -Force
$dir=$dir.FullName
$html=[IO.File]::ReadAllText($Page)
$checkCode=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'validate.js'))
$probe=Join-Path $dir 'controls.html'
if($Page -eq $probe) { throw 'Use a separate QA directory.' }
[IO.File]::WriteAllText($probe,$html.Replace('</body>',"<script>$checkCode</script></body>"),[Text.UTF8Encoding]::new($false))
$engine='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$output=Join-Path $dir 'controls.out'
$errorLog=Join-Path $dir 'controls.err'
$flags=@('--headless=new','--no-first-run','--disable-extensions','--disable-gpu','--disable-background-networking','--no-default-browser-check','--hide-scrollbars',('--user-data-dir="'+$dir+'\Profile"'),'--virtual-time-budget=45000','--window-size=1400,950','--dump-dom',([uri]$probe).AbsoluteUri)
$browser=Start-Process -FilePath $engine -WindowStyle Hidden -ArgumentList $flags -PassThru -RedirectStandardOutput $output -RedirectStandardError $errorLog
if(!$browser.WaitForExit(120000)){throw 'Timeout in Edge headless verification.'}
Start-Sleep -Milliseconds 450
$dom=[IO.File]::ReadAllText($output)
if(!$dom.Contains('<body>PASS 99 104</body>')){
  Write-Output $dom.Substring([Math]::Max(0,$dom.Length-320))
  throw 'Offline verification failed.'
}
Write-Output 'PASS 99 renders and 104 embedded images.'

