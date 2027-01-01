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
$names=@('起步、行走与停步','左手挥手','鞠躬','坐下','起身')
$src=@('HOLD   /   S0_normal_walk_0     ·     120 Hz','Bandai Namco Research   /   Wave left     ·     30 Hz','Bandai Namco Research   /   Bow     ·     30 Hz','CMU   /   14_31     ·     120 Hz','CMU   /   14_31     ·     120 Hz')
for($i=0;$i -lt 5;$i++){foreach($end in 0,1){
 $bmp=[Drawing.Bitmap]::new(1500,860)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $g.Clear([Drawing.ColorTranslator]::FromHtml('#101725'))
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 $titles=@('V38   原程序动作','V38.5   动捕初转','V39   接触修正与二次运动')
 if($end){$titles[0]='V38   片段结束，停在末帧'}
 $colors=@('#F2C89A','#B5CCFA','#73E1C9')
 for($j=0;$j -lt 3;$j++){
  $x=21+492*$j
  $fill=[Drawing.Drawing2D.LinearGradientBrush]::new([Drawing.Rectangle]::new($x,100,474,670),[Drawing.ColorTranslator]::FromHtml('#253348'),[Drawing.ColorTranslator]::FromHtml('#43536B'),90.0)
  $g.FillRectangle($fill,$x,100,474,670)
  $fill.Dispose()
  $brush=solidBrush15 $colors[$j]
  $g.FillRectangle($brush,$x,96,474,4)
  $g.FillRectangle($brush,$x,27,44,44);$brush.Dispose()
  label15 ('ABC'[$j]) ($x+9) 29 29 '#111A28' $true
  label15 $titles[$j] ($x+55) 32 24 $colors[$j] $true
 }
 label15 ('0'+($i+1)+'    '+$names[$i]) 19 795 26 '#EDF4FF' $true
 label15 $src[$i] 511 802 18 '#BAC9DF'
 label15 '基石少女     /     24 fps    ·    原速 1×' 1144 799 20 '#8EDACF' $true
 $bmp.Save((Join-Path $PSScriptRoot "cards/$i-$end.png"),[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose()
}}