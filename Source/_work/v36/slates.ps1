$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'grid.ps1')
$null=New-Item -ItemType Directory -Force -Path cards
$parts= @('标准站姿','侧平举与前伸','屈肘与腕部旋转','握拳与拇指单动','双手近胸','转头与俯仰','旋转与弯腰','提膝与浅蹲','回到站姿')
$range=@(1,32,96,143,177,206,282,335,378,386)
for ($i=0;$i -lt $parts.Count;$i++){
 $canvas=[Drawing.Bitmap]::new(1120,900);$g=[Drawing.Graphics]::FromImage($canvas)
 $g.TextRenderingHint='AntiAliasGridFit';$g.SmoothingMode='AntiAlias';$g.Clear([Drawing.ColorTranslator]::FromHtml('#303C54'))
 rule15 0 0 287 900 '#101A2B'
 rule15 28 39 36 4 '#85DED8'
 label15 'RIG   /   36' 76 26 20 '#89E6DA' $true
 label15 '基石少女' 22 69 42 '#EFF3FF' $true
 label15 '基础动作测试' 25 135 23 '#D7E0F2'
 label15 'RIG_FEMEND    •    24 fps' 26 179 16 '#90A6C4'
 rule15 26 230 231 1 '#43516A'
 for($j=0;$j -lt $parts.Count;$j++){
  $cy=267+$j*53;$color='#A9B8CF';$isOn=$i -eq $j
  if($isOn){rule15 0 ($cy-6) 286 44 '#213A4C';rule15 0 ($cy-6) 4 44 '#84DFD6'; $color='#95F1E0'}
  label15 ('{0:D2}' -f ($j+1)) 26 $cy 18 $color $isOn
  label15 $parts[$j] 71 ($cy-2) 20 $color $isOn
 }
 rule15 28 769 227 1 '#465976'
 label15 ('F {0:D3}    —    {1:D3}' -f $range[$i],($range[$i+1]-1)) 25 794 24 '#ECF1FF' $true
 label15 'BLENDER   /   CYCLES' 27 842 16 '#9FB3CE'
 $canvas.Save((Join-Path $PSScriptRoot ("cards/"+$i+".png")),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$canvas.Dispose()
}