$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'grid.ps1')
$mint='#89E2D5'; $muted='#AEBFDA';$snow='#F6F6FC';$warm='#F4CC9A'
function exportProof([string]$name,[string]$foot,[int]$quality=94) {
 label15 $foot 34 ($canvas.Height-53) 22 $muted
 $canvas.Save((Join-Path $PSScriptRoot ("plates/"+$name+".png")),[Drawing.Imaging.ImageFormat]::Png)
 $codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object MimeType -eq 'image/jpeg'
 $params=[Drawing.Imaging.EncoderParameters]::new(1)
 $params.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]$quality)
 $canvas.Save((Join-Path $PSScriptRoot ("plates/"+$name+".jpg")),$codec,$params)
 $params.Dispose();$g.Dispose();$canvas.Dispose()
}
function tag37($t,$x,$y,$w,$color=$mint){
 rule15 $x $y $w 3 $color
 label15 $t $x ($y+7) 24 $color $true
}
