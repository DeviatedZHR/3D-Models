$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Set-Location -LiteralPath $PSScriptRoot
function solidBrush15([string]$color){return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))}
function label15([string]$s,[float]$x,[float]$y,[int]$sz=26,[string]$color='#E6EBF4',[bool]$bold=$false){
 $f=[Drawing.Font]::new('Microsoft YaHei UI',[single]$sz,[Drawing.FontStyle][int]$bold,[Drawing.GraphicsUnit]::Pixel)
 $b=solidBrush15 $color
 $g.DrawString($s,$f,$b,$x,$y)
 $f.Dispose();$b.Dispose()
}
function panel15($name,[int]$x,[int]$y,[int]$w,[int]$h,[single]$cx=.5,[single]$cy=.5,[single]$z=1){
 $im=[Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath ($name+'.png')))
 $s=[Math]::Max($w/$im.Width,$h/$im.Height)*$z
 $sw=$w/$s;$sh=$h/$s
 $sx=[Math]::Min([Math]::Max(0.0,$im.Width*$cx-$sw/2),$im.Width-$sw)
 $sy=[Math]::Min([Math]::Max(0.0,$im.Height*$cy-$sh/2),$im.Height-$sh)
 rule15 $x $y $w $h '#34455C'
 $dest=[Drawing.RectangleF]::new($x,$y,$w,$h)
 $src=[Drawing.RectangleF]::new($sx,$sy,$sw,$sh)
 $g.DrawImage($im,$dest,$src,[Drawing.GraphicsUnit]::Pixel)
 $im.Dispose()
}
function rule15($x,$y,$w,$h,[string]$color){
 $b=solidBrush15 $color
 $g.FillRectangle($b,[int]$x,[int]$y,[int]$w,[int]$h);$b.Dispose()
}
function newSheet15([int]$w,[int]$h,[string]$heading,[string]$sub,[string]$letter){
 $script:canvas=[Drawing.Bitmap]::new($w,$h)
 $script:g=[Drawing.Graphics]::FromImage($canvas)
 $g.TextRenderingHint='AntiAliasGridFit';$g.SmoothingMode='AntiAlias';$g.InterpolationMode='HighQualityBicubic'
 $g.Clear([Drawing.ColorTranslator]::FromHtml('#101828'))
 label15 $heading 33 20 44 '#F3F5FC' $true
 label15 $sub 35 88 24 '#B0C0DB'
 label15 ('V35     /     '+$letter) ($w-348) 36 23 '#87E2D7' $true
}
function endSheet15([string]$name,[string]$s){
 label15 $s 34 ($canvas.Height-53) 22 '#ADBFDE'
 $canvas.Save((Join-Path $PSScriptRoot ("plates/"+$name+".png")),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$canvas.Dispose()
}
$ErrorActionPreference = 'Stop'
[void](New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot 'plates') -Force)
