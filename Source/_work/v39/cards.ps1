$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'grid.ps1')
$null=New-Item -ItemType Directory -Force -Path cards
$parts=@('展臂与前伸','屈肘、转腕与松握','步行与重心转移','挥手与袖筒回落','俯身与回步','屈膝与落座','起身与复位','无风静定','上体转动与急停','反向转动与回正','微风与阵风','撤风后回稳')
$range=@(701,734,776,818,852,918,954,981,1004,1028,1066,1115,1161)
$desc=@('观察肩缝、上臂与袖口','观察肘部和白内袖','观察髋部、裙摆与光羽','观察袖口、肩部避让和领巾','观察银发、飘带和腰侧','观察裙片覆盖和膝部间隙','观察蓝缎尖端与前襟','头部局部近景','第 1016 帧停转，观察发梢','第 1042 帧停转，观察反向回摆','侧风向画面右方，比较袖口、裙摆和光羽','从第 1115 帧起外加风速为零')
for ($i=0;$i -lt $parts.Count;$i++){
 $canvas=[Drawing.Bitmap]::new(1600,1040);$g=[Drawing.Graphics]::FromImage($canvas)
 $g.TextRenderingHint='AntiAliasGridFit';$g.SmoothingMode='AntiAlias';$g.Clear([Drawing.ColorTranslator]::FromHtml('#101828'))
 $v=if($i -lt 7){'V38   /   原动作'}else{'V38   /   同动作固定对照'}
 label15 $v 23 27 33 '#F4CE9E' $true
 label15 'V39   /   二次运动' 823 27 33 '#89E2D5' $true
 label15 '基石少女    ·    动态复核' 494 38 22 '#B7C7E1'
 label15 'CYCLES     /     24 FPS' 1333 38 21 '#B7C7E1'
 rule15 15 88 770 4 '#F4CE9E';rule15 815 88 770 4 '#89E2D5'
 rule15 15 100 770 874 '#34455C';rule15 815 100 770 874 '#34455C'
 label15 $parts[$i] 20 984 27 '#EAF1FD' $true
 label15 $desc[$i] 444 989 22 '#B3C5DD'
 label15 ('F  {0:D3}    —    {1:D3}' -f $range[$i],($range[$i+1]-1)) 1314 986 25 '#88DFD1' $true
 $canvas.Save((Join-Path $PSScriptRoot ("cards/"+$i+".png")),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$canvas.Dispose()
}