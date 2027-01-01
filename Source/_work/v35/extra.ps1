param([string]$set='all')
. (Join-Path $PSScriptRoot 'grid.ps1')
function lab35([int]$x,[int]$width,[string]$s,[string]$c) {
 rule15 $x 143 $width 3 $c
 label15 $s $x 158 24 $c $true
}
if($set -in 'all','ref'){
newSheet15 1890 2344 '参考审查    /    轮廓与层次' '原 PMX 对照裁片及身材，佩丽卡对照曲面和细节密度。右两列使用相同灯光和渲染条件。' '08    STUDY'
$i=0
foreach ($d in 'PMX','Perlica','V34','V35'){
 $x=34+458*$i
 lab35 $x 446 (@('原 PMX   ·   贴图直出','佩丽卡   ·   原工程','基石少女   ·   V34','基石少女   ·   V35')[$i]) (@('#E9CE9B','#C6CCF8','#B4CEE4','#8EE6D8')[$i])
 panel15 ("views/$d/front") $x 213 446 670
 panel15 ("views/$d/HR45") $x 954 446 438
 panel15 ("views/$d/HL90") $x 1461 446 397
 panel15 ("views/$d/torso") $x 1910 446 348 .5 .56
 $i++
}
label15 '斜侧    /    眼眶、刘海和面颊的空间关系' 34 901 24
label15 '侧视    /    发层衔接与耳下弧度' 34 1409 24
label15 '肩颈    /    领口、外套和袖山的体积' 34 1863 24
endSheet15 'reference' '各列采用相同正交取景。前两列保留各自造型和着色方式，佩丽卡使用原工程 EEVEE 与 AgX，仅比较结构。'
}
if($set -in 'all','guard'){
newSheet15 1672 1536 '贴身安全裤    /    独立内层' '仅展示衣物本身。深蓝哑光面料、双侧薄包边与独立裤脚，保留厚度修改器。' '09    LAYER'
lab35 36 984 '正视    /    主体与两个裤脚' '#91E3D7'
lab35 1042 590 '标准站姿    /    贴合检查' '#C2D5F0'
panel15 'views/layer/layer' 36 217 984 612
rule15 1042 217 590 612 '#1B2B42'
$i=0
foreach($w in @(@('内层厚度','0.62 mm'),@('受测顶点至皮肤的中位距离','1.83 mm'),@('皮肤向外采样命中','1,612  /  1,612'),@('与腿部、内裙及外套相交','0 对'))){
 $y=249+144*$i
 label15 $w[0] 1076 $y 23 '#B8CCE5'
 label15 $w[1] 1076 ($y+40) 37 '#E7F3FA' $true
 $i++
}
label15 '斜侧    /    腰口与裤管' 36 860 25 '#91E3D7'
label15 '背面    /    包边连续性' 846 860 25 '#91E3D7'
panel15 'views/layer/layer45' 36 912 790 490
panel15 'views/layer/layerback' 846 912 786 490
endSheet15 'guard' '以站姿大腿表面为制版依据，腰口向上延伸。距离统计排除高于 944 mm 的延伸区域。运动状态需另做形变测试。'
}
