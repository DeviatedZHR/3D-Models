$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
python pack.py
if($LASTEXITCODE -ne 0) {throw "Failed to package"}
foreach($task in @('full 1006,1080 #full','face 1206,930 #face','torso 1310,918 #torso','wing 1126,1024 #wing','right 1206,930 #face-side','back 1006,1080 #full-back-grey','side 1310,918 #torso-left-side','socks 1046,1016 #socks','figure 1006,1080 #full-right-shape')){
 $x=$task.Split(' ')
 & "$PSScriptRoot\smoke.ps1" $x[0] 'view' $x[1] $x[2] > "$PSScriptRoot\qa-last.log"
 if(!(Test-Path -LiteralPath ($x[0]+'.png'))) {throw "Failed $task"}
 Get-Item -LiteralPath ($x[0]+'.png')|Select-Object Name,Length
}

