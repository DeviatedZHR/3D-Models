param([string]$set='all')
. (Join-Path $PSScriptRoot 'grid.ps1')
function heading34([int]$x,[int]$w,[string]$t,[string]$col) {
 rule15 $x 145 $w 3 $col
 label15 $t $x 157 24 $col $true
}
function two34 {
 heading34 36 810 'V33     /     原材质' '#BECCE5'
 heading34 862 810 'V34     /     分层着色' '#8BE9DA'
}
function pair34([string]$img,[int]$y,[int]$h,[double]$cx=.5,[double]$cy=.5,[double]$z=1) {
 panel15 ('views/V33/'+$img) 36 $y 810 $h $cx $cy $z
 panel15 ('views/V34/'+$img) 862 $y 810 $h $cx $cy $z
}
if($set -in 'all','main'){
newSheet15 1708 2096 '基石少女    /    从虹膜到衣领' '同一站姿、镜头和灯光。依次观察颊面转折、瞳芯周围的蓝紫层次和胸前的材质区别。' '01   PORTRAIT'
two34
pair34 'studio' 205 971 .50 .491
label15 '眼部特写    /    观察上睑投影和虹膜下缘的透光' 36 1198 24
pair34 'eyes' 1243 290
label15 '肩颈与衣领    /    比较蓝布、缎带和金属胸针' 36 1550 24
pair34 'chest' 1595 428 .5 .327
endSheet15 'compare' 'Cycles  ·  Standard     固定正交比例，图版底色仅用于衬托透明背景。工程保留 V33 面部、上眼眶和衣片几何。'
newSheet15 1708 2126 '服装与饰品    /    光泽和透明度' '同一组 PMX 贴图。观察白缎和银饰的反射宽度、蓝布的接缝，以及鞋面和光羽的边缘。' '02   SURFACES'
two34
pair34 'bow' 206 590 .5 .411
label15 '光羽与蓝衣    /    侧后视角' 36 809 24
pair34 'wing' 850 688 .5 .485
label15 '皮鞋与袜面    /    保留鞋头和鞋底的明暗分界' 36 1552 24
pair34 'shoes' 1598 452 .5 .52
endSheet15 'surface' '光羽由底层、羽脉和薄边分开透射。不同背景、视角及羽片重叠层数会改变可见颜色。'
newSheet15 1708 2176 '银发    /    亮带与层次' '保留原有发束与刘海透明遮罩。对比发旋、耳侧暗部和后颈内层的受光。' '03   SILVER'
two34
pair34 'HR45' 205 655 .50 .48
label15 '侧视    /    耳侧短发和贴脸长束' 36 872 24
pair34 'HL90' 918 610 .5 .55
label15 '后颈    /    外层发尾与内衬' 36 1540 24
pair34 'nape' 1581 527
endSheet15 'silver' '丝光沿发束切线分成宽窄两层。极侧视角仍能看出部分发束的片状结构，保留给定稿阶段检查。'
newSheet15 1740 2296 '原片参考    /    角色辨识度' '以视频 8 为主要衣装参考，视频 6 核对面部，视频 7 仅观察坐姿下可见的肩部和领口。' '04   REFERENCE'
heading34 36 544 '视频原帧' '#F6D892'
heading34 598 544 'V33    /    标准站姿' '#B1C3E1'
heading34 1160 544 'V34    /    标准站姿' '#8CEADC'
$dir='../shared/v30/refsrc/bodyref/'
label15 '08    /    2.875 s      开襟、裙摆和白领巾' 35 204 24
panel15 ($dir+'ref8_2.875') 36 245 544 674 .5 .46 1
panel15 'views/V33/fashion' 598 245 544 674
panel15 'views/V34/fashion' 1160 245 544 674
label15 '06    /    6.300 s      眼神、脸颊和逆光下的发束' 35 939 24
panel15 '../shared/v30/refsrc/ref/open' 36 983 544 540 .5 .475 1
panel15 'views/V33/HL30' 598 983 544 540 .5 .475 1.145
panel15 'views/V34/HL30' 1160 983 544 540 .5 .475 1.145
label15 '07    /    3.000 s      领口和袖根的受光' 35 1546 24
panel15 ($dir+'ref7_3') 36 1590 544 630 .506 .405 1.73
panel15 'views/V33/torso' 598 1590 544 630
panel15 'views/V34/torso' 1160 1590 544 630
endSheet15 'video' '左列保留原片透视、光线和动作，右两列同机位。原片画幅与 A 站姿不一致，不作逐像素误差判断。'
}
if($set -in 'all','lights'){
newSheet15 1804 2240 '换光实渲    /    三种照明条件' '相机和材质保持不变。关闭附加逆光、恢复默认光、从右侧降低主光高度，比较明暗变化。' '05   LIGHT'
heading34 36 568 '中性    /    关闭附加逆光' '#BDCCE3'
heading34 618 568 '默认    /    左前上方主光' '#96EADF'
heading34 1200 568 '侧光    /    右前低位主光' '#F8DBA6'
$i=0
foreach ($folder in 'V34_N','V34','V34_R'){
 $x=36+582*$i
 panel15 ("views/$folder/face") $x 208 568 578
 panel15 ("views/$folder/torso") $x 847 568 538
 panel15 ("views/$folder/wing") $x 1448 568 706
 $i++
}
label15 '肩颈、领巾和金属    /    观察高光是否随主光移动' 36 800 24
label15 '透明光羽    /    观察斜向反光与底层蓝衣的关系' 36 1400 24
endSheet15 'light' '右列保留逆光，仅改变主光方向。银发、皮肤、虹膜、布料与光羽使用同一个方向控制器。'
}
if($set -in 'all','final'){
newSheet15 1804 1938 '标准 A 站姿    /    三视图' '统一正交投影和画幅，检查发尾、肩线、衣摆、膝部间距与脚跟。' '06   ORTHO'
heading34 36 568 '正视' '#96EADF'
heading34 618 568 '右侧 90°' '#96EADF'
heading34 1200 568 '背面' '#96EADF'
$i=0
foreach ($id in 'front','R90','back'){
 $x=36+582*$i
 panel15 ("views/V34/$id") $x 206 568 900
 $i++
}
label15 '灰模与着色    /    领口、衣襟和肩袖' 36 1124 24
$i=0
foreach ($id in 'V34_C','V34_N','V34'){
 $x=36+582*$i
 label15 (@('不透明灰模','中性光','默认光')[$i]) $x 1179 23 '#B6C9DF'
 panel15 ("views/$id/torso") $x 1220 568 622
 $i++
}
endSheet15 'ortho' '灰模使用独立柔光和统一不透明材质，透明发梢及光羽会显示出完整几何边界。'
}