param([string]$Exe,[string]$Page,[string]$Target,[string]$Label)
$ErrorActionPreference="Stop"
$here = (Resolve-Path -LiteralPath $Target).Path
if (-not (Split-Path -Leaf $here).StartsWith("job-")) {throw 'Invalid test folder'}
$log = Join-Path $here 'check.log'
$profile = Join-Path $here 'edge'
$url = [System.Uri]::new((Get-Item -LiteralPath $Page).FullName).AbsoluteUri
if ($Label -ne "PERF71") {$url += '#qa-events'}
$env:TEMP=$here
$env:TMP=$here
$edge=Start-Process -FilePath $Exe -WindowStyle Hidden -ArgumentList @("--user-data-dir=""$profile""","--headless=new","--no-first-run","--no-default-browser-check","--disable-background-networking","--disable-background-timer-throttling","--disable-renderer-backgrounding","--enable-logging=stderr","--use-angle=d3d11","--window-size=1440,900",$url) -PassThru -RedirectStandardError $log
try{
    for ($i=0;$i -lt 300;$i++) {
        Start-Sleep -Milliseconds 400
        if ((Test-Path -LiteralPath $log) -and (Select-String -LiteralPath $log -SimpleMatch -Pattern "$Label {" -Quiet)) {break}
        if ($edge.HasExited) {break}
    }
}finally{
    if (!$edge.HasExited) {Stop-Process -Id $edge.Id}
    Start-Sleep -Milliseconds 1300
}
