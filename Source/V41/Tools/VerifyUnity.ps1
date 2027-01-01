param([string]$Unity=$env:UNITY_EDITOR,[switch]$Player)
$ErrorActionPreference='Stop'
$folder=Split-Path -Parent $PSScriptRoot
$project=(Resolve-Path -LiteralPath (Join-Path $folder 'Project')).Path
if(!$Unity){
 $Unity=Join-Path $env:ProgramFiles 'Unity\Hub\Editor\6000.0.62f1\Editor\Unity.exe'
}
if(!(Test-Path -LiteralPath $Unity -PathType Leaf)){throw "Set -Unity to your licensed Unity Editor executable. Target is Unity 6000.0.62f1. No installs attempted."}
if((Split-Path -Leaf $Unity) -ne 'Unity.exe'){throw 'Use the Editor executable, not Hub.'}
if(Test-Path -LiteralPath (Join-Path $project 'Temp/UnityLockfile')){throw 'Project is open. Use Tools > Keystone 41 in Editor.'}
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$methods=@('Batch')
if($Player){$methods+='Player'}
foreach($method in $methods){
 $log=Join-Path $folder ("Unity-$method-$stamp.log")
 $params=@('-batchmode','-quit','-projectPath',('"'+$project+'"'),'-executeMethod',('Keystone41.ProjectSetup.'+$method),'-logFile',('"'+$log+'"'))
 $proc=Start-Process -FilePath $Unity -WindowStyle Hidden -ArgumentList $params -WorkingDirectory $project -Wait -PassThru
 if($proc.ExitCode -ne 0){throw "Unity $method failed. Check $log"}
}
foreach($file in @('MeshAudit.json','BindMeshAudit.json','HoldMeshAudit.json')){
 $obj=Get-Content -LiteralPath (Join-Path $project "K41_Results/$file") -Raw | ConvertFrom-Json
 if($obj.status -ne 'PASS'){throw "$file not passed"}
}
Write-Output "Editor checks completed. See $project\K41_Results. Rendering and performance require a foreground player."
