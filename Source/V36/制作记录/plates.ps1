param([string]$pick='all')
. (Join-Path $PSScriptRoot 'grid.ps1')
function Caption36($name,$x,$y,$len,$accent='#8FE0D6'){
 rule15 $x $y $len 3 $accent
 label15 $name ($x+1) ($y+8) 24 $accent $true
}
if($pick -in @('all','fit')){
 newSheet15 1636 1952 '基石少女   /   挂领与肩颈贴合' '同一 A 站姿与摄影机。对照白领前缘、肩后空隙和挂颈胸片，保留正面的圆形开孔。' '01   FIT'
 Caption36 'V35     原始站姿' 34 145 774 '#B4C3DF'
 Caption36 'V36     正式蒙皮' 826 145 774
 $names=@('neckR','neckRear','neckFront')
 $labs=@('侧面     /     颈前缘','斜后     /     领片下缘','斜前     /     胸片与锁骨')
 for($i=0;$i -lt 3;$i++){
  $y=197+$i*551
  panel15 ('views/V35/'+$names[$i]) 34 $y 774 536 .50 .47
  panel15 ('views/final/'+$names[$i]) 826 $y 774 536 .50 .47
  $u=216;if($i -eq 2){$u=268}
  rule15 34 ($y+490) $u 46 '#1B2A40';label15 $labs[$i] 47 ($y+499) 20 '#E8EEF9' $true
 }
 endSheet15 'fit' '同组内搭顶点至皮肤的中位距离    领口 10.44 → 2.29 mm     胸前 20.66 → 3.13 mm     后背 19.27 → 4.79 mm'
}
if($pick -in @('all','review')){
 newSheet15 1610 1810 '基石少女   /   动作中的局部修正' '两列均使用 V36 骨架。通过同机位对照检查侧发、肩颈与拇指形态，静止 A 站姿的对照另页展示。' '02   CHECK'
 Caption36 'V36     初次联调' 34 142 762 '#B4C3DF'
 Caption36 'V36     复测' 812 142 762
 $sn=@('yoke','reach','clench');$num=@('055   侧平举','085   前伸','149   握拳')
 for($i=0;$i -lt 3;$i++){
  $y=196+$i*514
  $cy=@(.353,.398,.500)[$i];$cx=@(.5,.335,.5)[$i];$zoom=@(1.08,1.34,1.0)[$i]
  panel15 ('intermediate/'+$sn[$i]) 34 $y 762 499 $cx $cy $zoom
  panel15 ('views/final/'+$sn[$i]) 812 $y 762 499 $cx $cy $zoom
  rule15 34 ($y+456) 193 43 '#1B2A40';label15 $num[$i] 44 ($y+462) 20 '#DEEBFD'
 }
 endSheet15 'review' '上举由肩肘相对高度控制发梢让位。前伸时检查肩袖与发尾的接触，握拳时拇指收回食指外侧。'
}
if($pick -in @('all','details')){
 newSheet15 1610 1870 '基石少女   /   手部与下肢' '近景使用相同动作时间轴。先查看单指驱动，再核对袖口结构与屈膝时的衣片关系。' '03   DETAIL'
 $names=@('thumb0','thumb1','grip','palms','step','knee')
 $labs=@('161    拇指基准','169    拇指单独转动 20°','149    四指内收','191    双手近胸','345    提膝','369    浅蹲')
 for($i=0;$i -lt 6;$i++){
  $x=34+($i%2)*778;$y=140+[math]::Floor($i/2)*558
  Caption36 $labs[$i] $x $y 760
  panel15 ('views/final/'+$names[$i]) $x ($y+53) 760 484 .5 .49
 }
 endSheet15 'details' '161 至 169 帧仅拇指控制变化，阔袖、白色内袖及袖箍最大位移 0 mm。末行观察膝关节与袜口。'
}
if($pick -in @('all','angles')){
 newSheet15 1872 1600 '基石少女   /   标准站姿' '同画幅正交取景。比较下颌、肩线、裙长和光羽位置，重点查看主动修形之外的外观是否稳定。' '04   A-POSE'
 $names=@('front','L45','R90','back');$labs=@('正面','左前 45°','右侧 90°','背面')
 for($j=0;$j -lt 4;$j++){
  $x=32+$j*455;Caption36 $labs[$j] $x 141 445
  panel15 ('../v35/views/V35/'+$names[$j]) $x 194 445 658
  panel15 ('views/final/'+$names[$j]) $x 862 445 658
  label15 'V35' ($x+13) 209 22 '#D2DAEC' $true;label15 'V36' ($x+13) 877 22 '#94EFE2' $true
 }
 endSheet15 'angles' '两版保留同一头部、躯干和四肢比例。其余角度和全分辨率 PNG 请查看离线验收页。'
}
if($pick -in @('all','poses')){
 newSheet15 1816 2200 '基石少女   /   基础动作测试' '从连续渲染序列中选取。前伸和提膝段镜头缓慢绕转，便于观察纵深。' '05   MOTION'
 $shots=@(1,25,55,85,109,123,137,149,169,191,221,245,259,273,291,311,325,345,369,385)
 $labs=@('标准 A','垂手','侧平举','前伸','屈肘 90°','深屈肘','手腕转动','握拳','拇指单动','双手近胸','左转头','右转头','抬头','低头','左转体','右转体','轻弯腰','提膝','浅蹲','复位')
 for($i=0;$i -lt 20;$i++){
  $x=33+($i%5)*352;$y=146+[math]::Floor($i/5)*493
  Caption36 ( ('{0:D3}' -f $shots[$i])+'    '+$labs[$i]) $x $y 341
  panel15 ('views/motion/f{0:D4}' -f $shots[$i]) $x ($y+53) 341 389
 }
 endSheet15 'poses' '385 帧   /   24 fps      •      01 正式场景      •      同一模型与骨架，回位帧与起始帧对照见首尾。'
}
