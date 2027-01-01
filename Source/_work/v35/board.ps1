param([string]$set='all')
. (Join-Path $PSScriptRoot 'grid.ps1')
function heading34([int]$x,[int]$w,[string]$t,[string]$col) {
 rule15 $x 145 $w 3 $col
 label15 $t $x 157 24 $col $true
}
function two34 {
 heading34 36 810 'V34     /     基准' '#BECCE5'
 heading34 862 810 'V35     /     站姿定稿' '#8BE9DA'
}
function pair34([string]$img,[int]$y,[int]$h,[double]$cx=.5,[double]$cy=.5,[double]$z=1) {
 panel15 ('views/V34/'+$img) 36 $y 810 $h $cx $cy $z
 panel15 ('views/V35/'+$img) 862 $y 810 $h $cx $cy $z
}
if($set -in 'all','main'){
newSheet15 1708 2258 '基石少女    /    侧发与衣装' '同一标准 A 站姿、同一正交相机和灯光。对比耳际发束、翻领连接和裙摆折面。' '01    REVIEW'
two34
pair34 'HR45' 202 690 .5 .525 1.053
label15 '肩部    /    翻领、肩袖与前襟交界' 36 908 24
pair34 'hood' 950 467 .5 .353 1.05
label15 '腰胯    /    蓝外套与白裙的层次' 36 1434 24
pair34 'hip' 1479 706 .5 .625
endSheet15 'compare' '面部和上眼眶沿用 V34。调整集中在耳侧弧面与原有裁片，不改变标准站姿。'
newSheet15 1708 2128 '发束    /    弧面与分束边界' '侧发处理以弧度、截面和收尖为主，保留耳前长束、额角留白和原有的不对称发流。' '02    HAIR'
two34
pair34 'sideL' 205 622 .52 .535
label15 '对侧    /    观察外翻发梢和耳后内卷的连续性' 36 845 24
pair34 'sideR' 889 607 .5 .535
label15 '斜后    /    发尾、内衬与颈部间隙' 36 1511 24
pair34 'underhair' 1554 500 .5 .52
endSheet15 'hair' '头发主体新增形态键，可退回原先的几何形状。部分侧视边缘仍能看出发束分片。'
newSheet15 1740 2140 '肩缝    /    从分离到接合' '首轮移开相交裁片后，右肩出现细缝。沿原裁片的同位边建立藏蓝衬布，并在胸针座处收尾。' '03    SEAMS'
heading34 36 544 'V34    /    旧版' '#BED3E8'
heading34 598 544 '中间试样    /    仅分离裁片' '#F5DB9F'
heading34 1160 544 'V35    /    接合后' '#8CEADC'
$i=0
foreach($d in 'V34','test1','V35'){
 $x=36+562*$i
 panel15 ("views/$d/torso") $x 210 544 435 .698 .59 3.1
 panel15 ("views/$d/hood") $x 710 544 446 .5 .365 1.23
 $i++
}
label15 '斜侧观察    /    肩袖连接处' 35 661 23
label15 '裙面与后腰    /    同一机位下检查内裙和外层裁片' 35 1180 24
panel15 'views/V34/hem' 36 1242 825 720
panel15 'views/V35/hem' 879 1242 825 720
label15 'V34    /    后侧裙摆' 36 1980 24 '#BFD2EB'
label15 'V35    /    后侧裙摆' 879 1980 24 '#8CEADC'
endSheet15 'seams' '中间试样为低采样检查图。后肩厚边残留一对自交，胸针穿环等装配件仍有局部重叠。'
newSheet15 1740 2296 '原片参考    /    角色辨识度' '以视频 8 为主要衣装参考，视频 6 核对面部，视频 7 仅观察坐姿下可见的肩部和领口。' '04   REFERENCE'
heading34 36 544 '视频原帧' '#F6D892'
heading34 598 544 'V34    /    标准站姿' '#B1C3E1'
heading34 1160 544 'V35    /    标准站姿' '#8CEADC'
$dir='../shared/v30/refsrc/bodyref/'
label15 '08    /    2.875 s      开襟、裙摆和白领巾' 35 204 24
panel15 ($dir+'ref8_2.875') 36 245 544 674 .5 .46 1
panel15 'views/V34/fashion' 598 245 544 674
panel15 'views/V35/fashion' 1160 245 544 674
label15 '06    /    6.300 s      眼神、脸颊和逆光下的发束' 35 939 24
panel15 '../shared/v30/refsrc/ref/open' 36 983 544 540 .5 .475 1
panel15 'views/V34/HL30' 598 983 544 540 .5 .475 1.145
panel15 'views/V35/HL30' 1160 983 544 540 .5 .475 1.145
label15 '07    /    3.000 s      领口和袖根的受光' 35 1546 24
panel15 ($dir+'ref7_3') 36 1590 544 630 .506 .405 1.73
panel15 'views/V34/torso' 598 1590 544 630
panel15 'views/V35/torso' 1160 1590 544 630
endSheet15 'video' '左列保留原片透视、光线和动作，右两列同机位。原片画幅与 A 站姿不一致，不作逐像素误差判断。'
}
if($set -in 'all','lights'){
newSheet15 1804 2240 '换光实渲    /    三种照明条件' '相机和材质保持不变。关闭附加逆光、恢复默认光、从右侧降低主光高度，比较明暗变化。' '05   LIGHT'
heading34 36 568 '中性    /    关闭附加逆光' '#BDCCE3'
heading34 618 568 '默认    /    左前上方主光' '#96EADF'
heading34 1200 568 '侧光    /    右前低位主光' '#F8DBA6'
$i=0
foreach ($folder in 'V35_N','V35','V35_R'){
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
 panel15 ("views/V35/$id") $x 206 568 900
 $i++
}
label15 '灰模与着色    /    领口、衣襟和肩袖' 36 1124 24
$i=0
foreach ($id in 'V35_C','V35_N','V35'){
 $x=36+582*$i
 label15 (@('不透明灰模','中性光','默认光')[$i]) $x 1179 23 '#B6C9DF'
 panel15 ("views/$id/torso") $x 1220 568 622
 $i++
}
endSheet15 'ortho' '灰模使用独立柔光和统一不透明材质，透明发梢及光羽会显示出完整几何边界。'
}