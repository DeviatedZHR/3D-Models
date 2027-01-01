$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Set-Location -LiteralPath $PSScriptRoot
function solidBrush15([string]$color){return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))}
function label15([string]$s,[float]$x,[float]$y,[int]$sz=26,[string]$color='#E6EBF4',[bool]$bold=$false){
 $f=[Drawing.Font]::new('Microsoft YaHei UI',[single]$sz,[Drawing.FontStyle][int]$bold,[Drawing.GraphicsUnit]::Pixel)
 $b=solidBrush15 $color
 $g.DrawString($s,$f,$b,$x,$y)
 $f.Dispose();$b.Dispose()
}
$null=New-Item -ItemType Directory -Path 'cards' -Force
$names=@('准备','挥手','过渡','鞠躬','过渡','落座','过渡','坐稳','过渡','起身','过渡','起步与行走','收势')
$loc=@(701,719,785,813,884,900,959,965,1022,1029,1076,1092,1247,1277)
for($i=0;$i -lt 13;$i++){
 $bmp=[Drawing.Bitmap]::new(1500,860)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $g.Clear([Drawing.ColorTranslator]::FromHtml('#101725'))
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 $titles=@('V38.5   真人动捕初转','V39   原接触修正','V39.5   动作保真与衣料受压')

 $colors=@('#F2C89A','#B5CCFA','#73E1C9')
 for($j=0;$j -lt 3;$j++){
  $x=21+492*$j
  $fill=[Drawing.Drawing2D.LinearGradientBrush]::new([Drawing.Rectangle]::new($x,100,474,670),[Drawing.ColorTranslator]::FromHtml('#253348'),[Drawing.ColorTranslator]::FromHtml('#43536B'),90.0)
  $g.FillRectangle($fill,$x,100,474,670)
  $fill.Dispose()
  $brush=solidBrush15 $colors[$j]
  $g.FillRectangle($brush,$x,96,474,4)
  $g.FillRectangle($brush,$x,27,44,44);$brush.Dispose()
  label15 ('BCD'[$j]) ($x+9) 29 29 '#111A28' $true
  label15 $titles[$j] ($x+55) 32 24 $colors[$j] $true
 }
 label15 $names[$i] 18 796 24 '#EEF5FF' $true
 label15 '基石少女    /    39.5      运动对照' 511 796 23 '#EFF2FA' $true
 label15 '24 fps     /     原速    1×' 1210 799 21 '#9AE3D7' $true
 $bmp.Save((Join-Path $PSScriptRoot "cards/t$i.png"),[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose()
}
for($f=701;$f -le 1276;$f++){
 $bmp=[Drawing.Bitmap]::new(272,52)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $g.Clear([Drawing.ColorTranslator]::FromHtml('#101725'))
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 label15 ('F{0:0000}     /     1276' -f $f) 0 10 22 '#BFD2E6' $false
 $bmp.Save((Join-Path $PSScriptRoot "cards/f$f.png"),[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose()
}
