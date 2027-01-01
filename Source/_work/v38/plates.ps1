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
$wire=Get-Content -Raw -Encoding UTF8 wire.json | ConvertFrom-Json -AsHashtable
function wire38($sample,$x,$y,$c){
 $box=$wire[$sample]; $state=$g.Save();$g.SetClip([Drawing.Rectangle]::new($x,$y,487,198))
 $g.SmoothingMode='AntiAlias';rule15 $x $y 487 198 '#172639'
 $cx=$x+243;$cy=$y+99
 for($i=-5;$i -le 5;$i++){rule15 ($cx+45*$i) $y 1 198 '#23374B'}
 for($i=-2;$i -le 2;$i++){rule15 $x ($cy+45*$i) 487 1 '#23374B'}
 $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#6688A7'),1.8)
 foreach($q in $box.lines){
 $g.DrawLine($pen,[single]($cx+$q[0]*9),[single]($cy+$q[1]*9),[single]($cx+$q[2]*9),[single]($cy+$q[3]*9))
 }
 $pen.Dispose()
 $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($c),6.5)
 $q=$box.pair
 $g.DrawLine($pen,[single]($cx+$q[0]*9),[single]($cy+$q[1]*9),[single]($cx+$q[2]*9),[single]($cy+$q[3]*9))
 $fill=solidBrush15 '#F9FBFF'
 foreach($k in @(0,2)){$g.FillEllipse($fill,[single]($cx+$q[$k]*9-5),[single]($cy+$q[$k+1]*9-5),10,10)}
 $fill.Dispose();$pen.Dispose()
 $g.Restore($state)
}
newSheet15 2056 2324 '基石少女   /   前伸时的袖根与腋下' '每组从上到下为上身斜侧、袖根仰视和内侧肩缝线框。线框以测量边为中心，采用相同投影方向，每格 5 毫米。' '01   REACH'
$keys=@('1','70','85','385');$titles=@('中性站姿','前伸途中','完全前伸','恢复站姿')
for($j=0;$j -lt 4;$j++){
 $x=36+$j*499
 rule15 $x 144 487 3 $muted;label15 $titles[$j] $x 155 26 $snow $true
 label15 ('F '+$keys[$j].PadLeft(3,'0')) ($x+366) 159 22 $muted
}
foreach($row in @(0,1)){
 $y=207+$row*1026;$source=@('old','final')[$row];$c=@($warm,$mint)[$row];$version=@('V37','V38')[$row]
 $lens=@(3.136,13.953,17.706,3.136)
 if($row -eq 1){$lens=@(3.136,3.502,3.351,3.136)}
 for($j=0;$j -lt 4;$j++){
  $x=36+$j*499;$prefix='views/'+$source+'/'+$keys[$j]
  panel15 ($prefix+'_-59_reach') $x $y 487 367 .5 .48
  panel15 ($prefix+'_-103_ax') $x ($y+372) 487 355 .5 .53
  wire38 ($source+$keys[$j]) $x ($y+732) $c
  label15 $version $x ($y+946) 25 $c $true
  rule15 ($x+79) ($y+957) 219 9 '#2F4058'
  rule15 ($x+79) ($y+957) ([int]($lens[$j]*12)) 9 $c
  label15 ('{0:F3} mm' -f $lens[$j]) ($x+319) ($y+943) 26 $c $true
 }
}
exportProof 'edge' '高亮为肩缝第 289 号边，端点为 148 和 153。线框取邻近三圈网格，投影可能缩短。读数和长度条按世界坐标的三维距离计算。' 93

newSheet15 1912 1938 '基石少女   /   关节与衣饰' '上两排在相同机位对照。下两排取自 V38 骨骼动作，检查肘内侧、拇指、袖口和裙片。' '02   DETAIL'
$items=@('old/1_0_coat','old/137_20_hand','old/149_20_hand','final/1_0_coat','final/137_20_hand','final/149_20_hand','final/737_45_arm','final/744_60_arm','final/835_0_wave','final/161_17_hand','final/169_17_hand','final/941_87_hip')
$caps=@('V37   /   领巾与胸针','V37   /   转腕','V37   /   握拳','V38   /   领巾与胸针','V38   /   转腕','V38   /   握拳','肘部收拢','屈肘与袖筒','挥手时的袖口','拇指单动前','拇指单动后','落座侧视')
for ($k=0;$k -lt 12;$k++){
 $x=36+($k%3)*617;$y=141+[int][math]::Floor($k/3)*435
 $c=if($k -lt 3){$warm}else{$mint}
 rule15 $x $y 605 2 $c
 label15 $caps[$k] $x ($y+8) 24 $c $true
 label15 ('F '+($items[$k].Split('/')[1].Split('_')[0]).PadLeft(3,'0')) ($x+504) ($y+8) 22 $muted
 $cy=@(.49,.55,.55,.49,.55,.55,.57,.54,.38,.57,.57,.57)[$k]
 panel15 ('views/'+$items[$k]) $x ($y+50) 605 367 .5 $cy
}
exportProof 'joints' '拇指独立旋转 20°，两侧受检袖件最大位移为 0 毫米。落座时手与膝之间仍有余量，裙摆内衬在侧面可见少量暗边。' 93

newSheet15 1880 1980 '基石少女   /   行走至起身' '连续片段共 280 帧，24 帧每秒。按行从左至右，展示步态、挥手、弯腰与落座前后的衣片覆盖。' '03   MOTION'
$items=@('final/783_-34_body','final/796_39_body','final/807_12_body','motion/f0835','final/858_40_body','final/864_62_body','motion/f0898','motion/f0926','motion/f0932','motion/f0941','motion/f0960','final/980_0_body')
$caps=@('迈步','换步','前移','挥手','弯腰途中','俯身','回步','屈膝','落座途中','坐稳','起身途中','复位')
$ft=@(783,796,807,835,858,864,898,926,932,941,960,980)
for ($k=0;$k -lt 12;$k++){
 $x=36+($k%4)*455;$y=146+[int][math]::Floor($k/4)*588
 rule15 $x $y 443 3 $mint
 label15 $caps[$k] $x ($y+9) 25 $snow $true
 label15 ('F '+$ft[$k]) ($x+335) ($y+10) 23 $mint
 panel15 ('views/'+$items[$k]) $x ($y+53) 443 514 .5 .5
}
exportProof 'action' '同一套绑定与衣装。动作由骨骼和姿态驱动形态键控制，尚未加入重力、惯性或布料物理。' 94
