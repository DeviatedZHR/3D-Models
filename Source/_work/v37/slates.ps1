$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'grid.ps1')
$null=New-Item -ItemType Directory -Force -Path cards
$parts=@('放松与注视','自然眨眼','转头与微笑','开心与笑眼','惊讶与疑惑','认真与闭眼','说话口型','轻笑与复位','主光换向')
$range=@(401,419,431,454,489,534,579,613,630,665)
for ($i=0;$i -lt $parts.Count;$i++){
 $canvas=[Drawing.Bitmap]::new(1152,900);$g=[Drawing.Graphics]::FromImage($canvas)
 $g.TextRenderingHint='AntiAliasGridFit';$g.SmoothingMode='AntiAlias';$g.Clear([Drawing.ColorTranslator]::FromHtml('#303C54'))
 rule15 0 0 287 900 '#101A2B'
 rule15 28 39 36 4 '#85DED8'
 label15 'FACE    /    37' 76 26 20 '#89E6DA' $true
 label15 '基石少女' 22 69 42 '#EFF3FF' $true
 label15 '表情与注视' 25 135 23 '#D7E0F2'
 label15 'FACIAL RIG    /    24 fps' 26 179 16 '#90A6C4'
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