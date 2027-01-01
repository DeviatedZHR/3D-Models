$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
[void][IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot "boards"))
$names=@{F="正面";S="侧面";Q="斜侧";X="局部"}
function Add-Label([string]$str,$x,$y,$size,$col="d6e3f1",$style=0){
 $font=[Drawing.Font]::new("Microsoft YaHei UI",[single]$size,[Drawing.FontStyle]$style,[Drawing.GraphicsUnit]::Pixel)
 $pen=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml("#"+$col))
 $g.DrawString($str,$font,$pen,[single]$x,[single]$y)
 $pen.Dispose();$font.Dispose()
}
function New-Canvas($wid,$hei){
 $script:im=[Drawing.Bitmap]::new([int]$wid,[int]$hei)
 $script:g=[Drawing.Graphics]::FromImage($im)
 $g.Clear([Drawing.ColorTranslator]::FromHtml("#101b2a"))
 $g.TextRenderingHint="AntiAliasGridFit"
}
function Add-View($slot,$id,$x,$y){
 $a=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot "detail/$slot/$id.png"))
 $b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml("#304159"))
 $g.FillRectangle($b,[int]$x,[int]$y,$a.Width,$a.Height);$b.Dispose()
 $g.DrawImage($a,[Drawing.Rectangle]::new([int]$x,[int]$y,$a.Width,$a.Height),0,0,$a.Width,$a.Height,[Drawing.GraphicsUnit]::Pixel);$a.Dispose()
}
function Save-View($name){
 $co=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object MimeType -eq 'image/jpeg'
 $params=[Drawing.Imaging.EncoderParameters]::new(1)
 $params.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]96)
 $im.Save((Join-Path $PSScriptRoot $name),$co,$params)
 $params.Dispose();$g.Dispose();$im.Dispose()
}
foreach($pic in Get-ChildItem -File (Join-Path $PSScriptRoot "detail/D/*.png")){
 $id=$pic.BaseName;$t=$id[-1].ToString()
 $w=460;$h=644;if($t -eq "X"){$w=634;$h=552}
 New-Canvas ($w*2+48) ($h+80)
 Add-Label "V39.5   /   D" 15 16 21 "dbe3ef" 1
 Add-Label "V39.6   /   E" ($w+29) 16 21 "75e2d2" 1
 Add-Label ("F"+[int]$id.Substring(0,4)+"   ·   "+$names[$t]) ($w*2-118) 18 18 "f5d08c"
 Add-View "D" $id 16 60
 Add-View "Final" $id ($w+32) 60
 Save-View "boards/$id.jpg"
}
New-Canvas 1342 2052
Add-Label "基石少女    /    手部与裙襟接触" 23 20 37 "f2f6ff" 1
Add-Label "V39.6     MOTION    /    24 FPS" 940 31 23 "78e4d5" 1
Add-Label "V39.5    原动捕修正版" 24 94 25 "c8d5e6" 1
Add-Label "V39.6    分层接触与布料响应" 682 94 25 "78e4d5" 1
$k=0
foreach($row in @("1000X|坐稳    /    掌心与指腹落点","1065X|起身    /    裙面沿腿部回落，左手指尖仍与衣片相交","1085X|释放    /    右手离开腿侧，袖缘仍有交叠")){
 $id,$caption=$row.Split('|');$y=147+$k*621
 Add-View "D" $id 26 $y
 Add-View "Final" $id 682 $y
 Add-Label ("F"+$id.Substring(0,4)) 25 ($y+564) 22 "f5d08c" 1
 Add-Label $caption 135 ($y+564) 21
 $k++
}
Add-Label "同帧、同镜头、同光照   ·   左右以角色自身为准   ·   衣片下方的交线另见动态复核页" 25 1999 19 "9eb5cd"
Save-View "sheet.jpg"

