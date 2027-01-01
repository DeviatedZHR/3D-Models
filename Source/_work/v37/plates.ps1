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
newSheet15 2030 1602 '基石少女    /    表情与口型' '同一套面部控制器，固定正面镜头和主光。右侧独立调节眉形、眼睑与嘴部，口型采用真实下颌与唇部变形。' '01    FACE'
tag37 '自然放松     /     轻合量  0.09' 36 152 748
panel15 'views/motion/f0401' 36 204 748 778
tag37 'V36    原始开度' 36 1005 748 $muted
panel15 'views/old/e401' 36 1052 748 204 .5 .492
tag37 'V37    放松注视' 36 1277 748
panel15 'views/final/e401' 36 1324 748 204 .5 .492
$labels=@('微笑','开心','闭眼','惊讶','疑惑','认真','啊    /    AA','咿    /    EE','哦    /    OH')
$files=@('smile','happy','closed','surprise','puzzled','focus','aa','ee','oh')
for($i=0;$i -lt 9;$i++){
 $x=810+396*($i%3);$y=152+463*[Math]::Floor($i/3)
 tag37 $labels[$i] $x $y 389 $(if ($i -ge 6){$warm}else{$mint})
 panel15 ('views/rig/'+$files[$i]) $x ($y+52) 389 400 .5 .54 1.08
}
exportProof 'expressions' '左侧为第 401 帧与同机位局部对照。右侧为控制器单项实渲，动作中的混合表情见演示视频。'
newSheet15 2016 1686 '基石少女    /    视线与眨眼' '上方为固定头姿下的双眼共同注视。中间九档仅改变自然眨眼控制量。底部取自转头时的连续帧。' '02    GAZE'
$items=@('left','right','sky','floor');$labels=@('向画面左','向画面右','向上看','向下看')
for ($i=0;$i -lt 4;$i++){
 $x=36+976*($i%2);$y=144+297*[Math]::Floor($i/2)
 tag37 $labels[$i] $x $y 966
 panel15 ('views/rig/'+$items[$i]) $x ($y+50) 966 228 .5 .49
}
for ($i=0;$i -lt 9;$i++){
 $x=36+651*($i%3);$y=744+225*[Math]::Floor($i/3)
 label15 ('BLINK     /     '+[string](12.5*$i)+' %') $x $y 20 $muted $true
 panel15 ('views/rig/b'+$i) $x ($y+34) 641 179 .5 .49
}
rule15 36 1426 1943 2 '#4F607E'
for ($i=0;$i -lt 5;$i++){
 $x=36+390*$i;$n=$i+420
 label15 ('F '+$n) $x 1440 21 $warm $true
 panel15 ('views/motion/f0'+$n) $x 1478 382 134 .49 .422 2.23
}
exportProof 'blink' '第 420 至 424 帧保留真实时间间隔。自然闭合与笑眼使用不同弧线，半闭时可检查虹膜遮挡及下睑弧度。'
newSheet15 2016 1728 '基石少女    /    转头与换光' '左列为视频原帧局部，右侧为 V37 连续动作中的表情。两者保留各自的透视和布光，仅对照可见造型。' '03    LIGHT'
$captions=@('视频 8    /    3.583 s','视频 6    /    6.300 s','视频 6    /    6.500 s')
$refs=@('v8_086','v6_378','v6_390')
$ph=@(401,468,474)
$tt=@('放松注视','转向与微眯','笑眼与嘴角')
for($i=0;$i -lt 3;$i++){
 $y=148+496*$i;tag37 $captions[$i] 36 $y 487 $warm
 if ($i -eq 0){panel15 ('../v36/refs/'+$refs[$i]) 36 ($y+50) 487 430 .47 .215 3.28}
 else {panel15 ('../v36/refs/'+$refs[$i]) 36 ($y+50) 487 430 .274 .454 2.45}
 tag37 ('F '+$ph[$i]+'    /    '+$tt[$i]) 533 $y 487
 panel15 ('views/motion/f0'+$ph[$i]) 533 ($y+50) 487 430 .5 .365 1.45
}
tag37 '固定头姿    /    主光从左上转向右上' 1046 148 932
panel15 'views/final/f401' 1046 198 461 490 .5 .53 1.01
panel15 'views/final/f648' 1517 198 461 490 .5 .53 1.01
tag37 '左上方主光    /    F 401' 1046 718 932 $muted
panel15 'views/final/e401' 1046 768 932 305 .5 .48
tag37 '右上方主光    /    F 648' 1046 1103 932 $muted
panel15 'views/final/e648' 1046 1153 932 305 .5 .48
label15 '同一目光、同一表情、同一机位' 1046 1492 28 $snow $true
label15 '观察两眼上方的小镜点、颊面与鼻梁阴影的换侧。' 1046 1553 25 $muted
exportProof 'light' '视频 6 闭眼时为合唇浅笑，V37 第 474 帧为张口笑眼。两者嘴部表情和耳侧发束遮挡仍有区别。'
newSheet15 2150 1806 '基石少女    /    同机位复核' '前两排分别为 V36 与 V37。第三排为 V37 的补充观察角度，采用相同色彩管理与光源。' '04    VIEWS'
$angles=@('a-90','a-45','f401','a45','a90','a-30','down','a180','up','a30')
$cap=@('−90°','−45°','正面','+45°','+90°','−30°','俯视','背面','仰视','+30°')
for($i=0;$i -lt 15;$i++){
 $j=[int][Math]::Max(0,[Math]::Floor($i/5));$c=$i%5;$x=35+$c*418;$y=154+$j*525
 $ix=if ($i -gt 9){$i-5}else{$c}
 $ver=if($i -lt 5){'V36'}else{'V37'}
 $dir=if($i -lt 5){'old'}else{'final'}
 tag37 ($ver+'   /   '+$cap[$ix]) $x $y 407 $(if($i -lt 5){$muted}else{$mint})
 panel15 ('views/'+$dir+'/'+$angles[$ix]) $x ($y+50) 407 452 .5 .5
}
endSheet15 'angles' '两版正面均采用脸部特写机位，斜侧与俯仰机位适当放宽取景。侧发和衣物保持 V36 原结构。'
