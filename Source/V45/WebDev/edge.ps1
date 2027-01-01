param([string]$page,[string]$job,[string]$flags="",[string]$shot="0",[int]$maxSeconds=145)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $PSScriptRoot).Path
$path=[IO.Path]::Combine($root,'Scratch')
$null=New-Item -Type Directory -Path $path -Force
$profile=Join-Path $path ("Edge_"+$job+"_"+[Guid]::NewGuid().ToString("N").Substring(0,6))
if($page.StartsWith('http://127.0.0.1:')){$url=$page}else{$url=([uri](Resolve-Path -LiteralPath $page.Split('?')[0]).Path).AbsoluteUri;if($page.Contains('?')){$url+='?'+$page.Split('?')[1]}}
$br=Join-Path $path ($job+'.out')
$stderr=Join-Path $path ($job+'.err')
$opt=@('--headless=new','--use-angle=d3d11','--disable-extensions','--disable-background-networking','--no-first-run','--no-default-browser-check','--enable-precise-memory-info','--hide-scrollbars',('--user-data-dir="'+$profile+'"'))
if ($shot -eq '0'){$opt+='--dump-dom'}else{$opt+='--screenshot="'+$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($shot)+'"'}
if($flags -eq "custom"){$flags="--window-size=1250,900 --no-proxy-server"}
if($flags){$opt+=$flags.Split(' ')}
$opt+=$url
$proc=Start-Process -FilePath 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' -ArgumentList $opt -RedirectStandardOutput $br -RedirectStandardError $stderr -WindowStyle Hidden -PassThru
if(!$proc.WaitForExit(1000*$maxSeconds)){throw "Timeout $job"}
Start-Sleep -Milliseconds 350
Write-Output "$job exit $($proc.ExitCode) $((Get-Item -LiteralPath $br).Length) bytes"
if((Split-Path -Parent $profile) -eq $path -and (Split-Path -Leaf $profile) -match '^Edge_[a-zA-Z0-9_]+$' -and (Test-Path -LiteralPath $profile) -and !((Get-Item -LiteralPath $profile).Attributes -band [IO.FileAttributes]::ReparsePoint)){Remove-Item -LiteralPath $profile -Recurse -Force -ErrorAction SilentlyContinue}

