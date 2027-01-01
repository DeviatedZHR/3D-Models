$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'gfunctions.ps1')
newSheet15 1912 2130 '基石少女   /   步态与落座' '上两行看裙摆、腿部与袖口。下两行追踪同一蓝缎末梢与前襟在起身时的交线。' '03   CLOTH'
$ids=@('802_25_walk','931_-50_seat','964_50_hip')
$tags=@('802   迈步','931   落座','964   起身')
foreach($j in 0..2){
 $x=30+624*$j
 foreach($i in 0..3){
  $y=149+$i*479
  if($i -lt 2){
   $kind=@('固定驱动','V39 动态')[$i]
   $name='views/'+@('fixed','final')[$i]+'/'+$ids[$j]
   $title=$tags[$j]+'    /    '+$kind
  }else{
   $f=959+$j
   if($i -eq 2){$name='../v38/views/inspect/'+$f+'_21_coat'; $title='V38    /    '+$f+'    蓝缎末端'}else{$name='views/final/'+$f+'_21_rib';$title='V39    /    '+$f+'    蓝缎末端'}
  }
  $col=@($warm,$mint)[$i%2]
  rule15 $x $y 604 3 $col
  label15 $title $x ($y+6) 23 $col $true
  panel15 $name $x ($y+42) 604 425 .5 .51 1
 }
}
exportProof 'garment' '第 959–961 帧，蓝缎末端与前襟相交的三角面配对从 18、18、16 降至 0、0、0。胸针下方根部另计。' 93
