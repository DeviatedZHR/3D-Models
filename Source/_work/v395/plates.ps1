param([switch] $Preview)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Set-Location -LiteralPath $PSScriptRoot
function Write-BoardText([string]$words,[int]$lx,[int]$ly,[int]$sz,[string]$color,[int]$weight=0){
 $f=[Drawing.Font]::new('Microsoft YaHei UI',$sz,[Drawing.FontStyle]$weight,[Drawing.GraphicsUnit]::Pixel)
 $b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))
 $g.DrawString($words,$f,$b,$lx,$ly)
 $b.Dispose()
 $f.Dispose()
}
function Write-BoardJPEG($bmp,$path,$quality){
 $codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
 $a=[Drawing.Imaging.EncoderParameters]::new(1)
 $a.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]$quality)
 $bmp.Save((Join-Path $PSScriptRoot $path),$codec,$a)
 $a.Dispose()
}
$null=New-Item -ItemType Directory -Path boards -Force
$lbl=@('B    V38.5   动捕初转','C    V39   接触修正','D    V39.5   保真与接触')
$colors=@('#F4CD97','#BACAFF','#73E5D3')
$src='Fix'
if($Preview){$src='D'}
$D=@('B','C',$src)
$t=@(740,750,844,915,920,944,1000,1058,1065,1192)
$poses=@('抬臂','过头挥手','鞠躬','坐下前倾','屈髋','入座','掌面落裙','前移重心','起身','行走摆臂')
foreach($turn in @('F','S','Q','X')){
 for($k=0;$k -lt $t.Length;$k++){
  $idx=$t[$k]
  $files=$D|ForEach-Object { Join-Path $PSScriptRoot ('detail/'+$_+'/'+('{0:0000}' -f $idx)+$turn+'.png') }
  if(($files|Where-Object {!(Test-Path -LiteralPath $_)})){continue}
  $w=460;$h=644
  if($turn -eq 'X'){$w=634;$h=552}
  $img=[Drawing.Bitmap]::new((3*$w+32),$h)
  $g=[Drawing.Graphics]::FromImage($img)
  $g.Clear([Drawing.ColorTranslator]::FromHtml('#141F31'))
  for($col=0;$col -lt 3;$col++){
   $left=$col*($w+16)
   $rect=[Drawing.Rectangle]::new($left,0,$w,$h)
   $fill=[Drawing.Drawing2D.LinearGradientBrush]::new($rect,[Drawing.ColorTranslator]::FromHtml('#243447'),[Drawing.ColorTranslator]::FromHtml('#465771'),90.0)
   $g.FillRectangle($fill,$rect)
   $pic=[Drawing.Image]::FromFile($files[$col])
   $g.DrawImageUnscaled($pic,$left,0)
   $pic.Dispose();$fill.Dispose()
  }
  Write-BoardJPEG $img "boards/$idx$turn.jpg" 95
  $g.Dispose();$img.Dispose()
 }
}
$img=[Drawing.Bitmap]::new(1770,2550)
$g=[Drawing.Graphics]::FromImage($img)
$g.Clear([Drawing.ColorTranslator]::FromHtml('#101A2B'))
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
Write-BoardText '基石少女   /   动作保真与接触' 42 32 48 '#EFF7FF' 1
Write-BoardText 'V39.5     /     MOTION STUDY' 1320 51 24 '#73E5D3' 1
Write-BoardText '同一角色与播放时刻     ·     过头挥手、起身及坐稳后手部接触     ·     Cycles 实渲' 46 110 24 '#A5B8D1'
for($i=0;$i -lt 3;$i++){
 $x=45+$i*566
 $b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($colors[$i]))
 $g.FillRectangle($b,$x,169,550,4)
 $b.Dispose()
 Write-BoardText $lbl[$i] $x 187 28 $colors[$i] 1
}
$frames=@(750,1065,1000)
$views=@('F','S','X')
$captions=@('F750     挥手   /   比较手腕高度、肩线和发束间隙','F1065     起身   /   比较躯干前倾、重心前移和膝部伸展','F1000     坐稳   /   比较掌面朝向、裙片覆盖和领巾位置')
$topy=248
for($i=0;$i -lt 3;$i++){
 Write-BoardText $captions[$i] 44 $topy 24 '#D2DDEC'
 $topy+=49
 for($j=0;$j -lt 3;$j++){
  $x=45+566*$j
  $path=Join-Path $PSScriptRoot ('detail/'+$D[$j]+'/'+('{0:0000}' -f $frames[$i])+$views[$i]+'.png')
  $pic=[Drawing.Image]::FromFile($path)
  $hh=[int]($pic.Height*550/$pic.Width)
  $rect=[Drawing.Rectangle]::new($x,$topy,550,$hh)
  $b=[Drawing.Drawing2D.LinearGradientBrush]::new($rect,[Drawing.ColorTranslator]::FromHtml('#213248'),[Drawing.ColorTranslator]::FromHtml('#435772'),90.0)
  $g.FillRectangle($b,$rect)
  $g.DrawImage($pic,$rect);$pic.Dispose();$b.Dispose()
 }
 $topy+=$hh+28
}
Write-BoardText '动捕来源    Bandai Namco Research   /   CMU   ·   服装原作    宁嗲我叫那路多   ·   仅供个人研究' 48 2497 22 '#A2B6CC'
Write-BoardJPEG $img 'sheet.jpg' 94
$g.Dispose();$img.Dispose()
