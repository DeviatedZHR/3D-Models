$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'gfunctions.ps1')
$wire=Get-Content -Raw -Encoding UTF8 hairTrace.json|ConvertFrom-Json -AsHashtable
function Caption39($x,$y,$w,$t,$f,$color=$mint){
 rule15 $x $y $w 3 $color
 label15 $t $x ($y+9) 26 $color $true
 label15 ('F '+$f) ($x+$w-114) ($y+9) 23 $muted
}
newSheet15 2024 2040 '基石少女   /   停转后的发梢' '固定对照沿用 V38 绑定，在相同转身动作下取景。两排使用相同相机与光照，头部在第 1016 帧停止转动。' '01   INERTIA'
$times=@(1011,1016,1019,1025)
foreach($i in 0,1,2,3){
 $x=34+492*$i;$f=$times[$i];$what=@('转动中','停下','停后 0.125 秒','停后 0.375 秒')[$i]
 Caption39 $x 144 480 $what $f $warm
 panel15 ("views/fixed/"+$f+'_-16_hair') $x 200 480 423
 panel15 ("views/final/"+$f+'_-16_hair') $x 677 480 423
 label15 'V38   /   固定' $x 631 22 $warm $true
 label15 'V39   /   动态' $x 1107 22 $mint $true
}
label15 '反向停转后的位移' 33 1160 32 $snow $true
label15 '沿头部局部 X 轴，单位为毫米。每条线追踪同一根发束的梢点，零线为该姿态下的静止位置。' 363 1169 21 $muted
$g.SmoothingMode='AntiAlias'
foreach($tick in -2,0,2,4){
 $y=1442-($tick*38)
 rule15 116 $y 1860 ([int](1+($tick -eq 0))) '#4B647D'
 label15 ([string]$tick) 48 ($y-17) 21 $muted
}
foreach($tick in 1042,1044,1046,1048,1050,1052){
 $x=116+186*($tick-1042)
 rule15 $x 1266 1 267 '#395069';label15 ([string]$tick) ($x-30) 1543 21 $muted
}
$ix=0
foreach($key in @('fringe','cheek','nape','right')){
 $color=@('#F5CE8F','#F79FB5','#86E4DA','#A5B2FE')[$ix]
 $txt=@('刘海','贴颊','后颈','右侧发')[$ix]
 $c=$wire.groups[$key];$curve=$c.offset_xyz_mm
 rule15 (114+$ix*430) 1237 46 5 $color
 label15 ($txt+'   ·   顶点 '+$c.test_vertex) (174+$ix*430) 1221 22 $color $true
 $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($color),4);$brush=solidBrush15 $color
 for($i=0;$i -le 10;$i++){
  $x=116+$i*186;$y=1442-38*$curve[(341+$i)][0]
  if($i -gt 0){$g.DrawLine($pen,[single]$ax,[single]$ay,[single]$x,[single]$y)}
  $g.FillEllipse($brush,[single]($x-5),[single]($y-5),10,10)
  $ax=$x;$ay=$y
 }
 $pen.Dispose();$brush.Dispose();$ix++
}
foreach($j in 0,1,2,3){
 $x=34+$j*492;$q=@('1042_40_hair','1046_40_hair','1094_-89_hair','1094_163_hair')[$j]
 Caption39 $x 1590 480 @('反向停转','发梢回摆','侧风下的耳侧','后颈内外层')[$j] ($q.Split('_')[0])
 panel15 ('views/final/'+$q) $x 1643 480 315 .5 .69 1.10
}
exportProof 'hair' '57 组发束按根部到末端分配运动。曲线取自积分轨迹，末梢在基本静止后仍受重力方向影响，固定对照不含新增的物理响应。' 94
newSheet15 1960 1940 '基石少女   /   微风与停风' '相同站姿和光照。第 1066 帧起风，第 1115 帧外加风速归零。比较双侧发梢、衣摆和腰部光羽的不同响应。' '02   WIND'
$times=@(1065,1088,1116,1158)
foreach($i in 0,1,2,3){
 $x=34+476*$i;$f=$times[$i]
 Caption39 $x 148 463 @('起风前','风中','停风后 1 帧','停风后 43 帧')[$i] $f $warm
 panel15 ('views/fixed/'+$f+'_13_wind') $x 206 463 552
 label15 'V38   /   固定' $x 764 21 $warm $true
 panel15 ('views/final/'+$f+'_13_wind') $x 813 463 552
 label15 'V39   /   动态' $x 1371 21 $mint $true
}
foreach($j in 0,1,2,3){
 $x=34+$j*476;$q=@('fixed/1094_0_hair','final/1094_0_hair','fixed/1104_180_wind','final/1104_180_wind')[$j]
 $col=if(($j%2)-eq 0){$warm}else{$mint}
 Caption39 $x 1436 463 @('固定 · 发梢','动态 · 发梢','固定 · 腰羽','动态 · 腰羽')[$j] @(1094,1094,1104,1104)[$j] $col
 if ($j -lt 2) {panel15 ('views/'+$q) $x 1490 463 370 .5 .65 1.05}
 else {panel15 ('views/'+$q) $x 1490 463 370 .5 .69}
}
exportProof 'wind' '侧风中，内裙相对同姿态固定驱动的位移峰值约 23.0 毫米，光羽末端约 53.2 毫米。运动均来自离线求解并烘焙的动画曲线。' 94