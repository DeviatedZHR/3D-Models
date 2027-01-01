[CmdletBinding()]
param([switch]$Preview)
# Layout of source frames and two existing Blender renders, with all pixels in view.
# The preview uses C1 from V55, and is never written into Review.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$branch=Split-Path -Parent $PSScriptRoot
$root=Split-Path -Parent $branch
$review=Join-Path $branch 'Review'
$previous=Join-Path $root 'V55/Review'
$frames=Join-Path $root '_work/shared/frames'
$rightDir=if($Preview){$previous}else{$review}
$tag=if($Preview){'C1'}else{'F1'}
$outputPath=if($Preview){Join-Path $branch 'Temp/plate-preview.jpg'}else{Join-Path $review '基石少女-V55.1-原片对照.jpg'}
$cells=@(
    @{key='open';top=204;caption='视频 6   /   6.30 秒';details='上眼睑弧度、虹膜金色与鬓发层次'},
    @{key='cross';top=1156;caption='视频 8   /   0.00 秒';details='刘海分束、发顶高光与发梢轮廓'}
)
$cellWidth=648; $cellHeight=864; $gap=16; $margin=44
$width=2*$margin+3*$cellWidth+2*$gap
$height=2210
$right=$width-$margin
$columns=@($margin,($margin+$cellWidth+$gap),($right-$cellWidth))
$paper='#F4F6FB'; $ink='#142846'; $cool='#465E7B'; $rule='#CAD6E4'
$light='#ECF4FF'; $accent='#225FA9'; $ice='#B9DBFF'; $gold='#FFDB85'
$canvas=[Drawing.Bitmap]::new($width,$height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g=[Drawing.Graphics]::FromImage($canvas)
$resources=[System.Collections.Generic.List[System.IDisposable]]::new()
function New-PlateFont([string]$Family,[int]$Pixels,[string]$Style='Regular'){
    $font=[Drawing.Font]::new($Family,$Pixels,[Drawing.FontStyle]::$Style,[Drawing.GraphicsUnit]::Pixel)
    $resources.Add($font)
    return $font
}
function Write-PlateLabel([string]$Label,[Drawing.Font]$Font,[string]$Color,[int]$X,[int]$Y,[switch]$AlignRight){
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($Color))
    try {
        if($AlignRight){$X-=[int]$g.MeasureString($Label,$Font).Width}
        $g.DrawString($Label,$Font,$brush,[single]$X,[single]$Y)
    } finally {$brush.Dispose()}
}
function Add-PlateRule([int]$X,[int]$Y,[int]$W,[int]$H,[string]$Color){
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($Color))
    try {$g.FillRectangle($brush,$X,$Y,$W,$H)} finally {$brush.Dispose()}
}
function Add-PlateStar([single]$X,[single]$Y,[single]$Size,[string]$Color){
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($Color))
    try {
        [Drawing.PointF[]]$points=foreach($i in 0..7){
            $radius=if($i%2 -eq 0){$Size}else{0.275*$Size}
            $rad=$i*[math]::PI/4
            [Drawing.PointF]::new(($X+0.77*$radius*[math]::Cos($rad)),($Y+$radius*[math]::Sin($rad)))
        }
        $g.FillPolygon($brush,$points)
    }finally{$brush.Dispose()}
}
function Add-PlateFrame([string]$Path,[int]$X,[int]$Y){
    $img=[Drawing.Image]::FromFile($Path)
    $options=[Drawing.Imaging.ImageAttributes]::new()
    try {
        if([Math]::Abs($img.Width/$img.Height-0.75) -gt .0015){throw "Unexpected aspect ratio: $Path"}
        $options.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
        $g.DrawImage($img,[Drawing.Rectangle]::new($X,$Y,$cellWidth,$cellHeight),0,0,$img.Width,$img.Height,[Drawing.GraphicsUnit]::Pixel,$options)
    } finally {$img.Dispose();$options.Dispose()}
}
try {
    $g.Clear([Drawing.ColorTranslator]::FromHtml($paper))
    $g.SmoothingMode='AntiAlias'
    $g.InterpolationMode='HighQualityBicubic'
    $g.PixelOffsetMode='HighQuality'
    $g.TextRenderingHint='AntiAliasGridFit'
    $title=New-PlateFont 'Microsoft YaHei UI' 47 'Bold'
    $sub=New-PlateFont 'Microsoft YaHei UI' 37
    $label=New-PlateFont 'Microsoft YaHei UI' 31 'Bold'
    $caption=New-PlateFont 'Microsoft YaHei UI' 27
    $small=New-PlateFont 'Microsoft YaHei UI' 25
    $page=New-PlateFont 'Segoe UI Semibold' 30
    Add-PlateRule 0 0 $width 116 $ink
    Add-PlateStar ($margin+20) 59 26 $gold
    Add-PlateStar ($margin+41) 36 11 $ice
    Write-PlateLabel '基石少女' $title $light ($margin+64) 25
    Add-PlateRule ($margin+298) 39 2 41 '#527294'
    Write-PlateLabel '眼神与银发' $sub $ice ($margin+326) 33
    $version=if($Preview){'V55   /   C1     PREVIEW'}else{'V55.1   /   F1'}
    Write-PlateLabel $version $page $light $right 37 -AlignRight
    $newLabel=if($Preview){'V55-C1   排版预览'}else{'V55.1-F1   精修版'}
    $headings=@('原片参考','V55-H2   上一版',$newLabel)
    $inks=@($cool,$ink,$accent)
    for($j=0;$j -lt 3;$j++){
        Add-PlateRule $columns[$j] 148 6 32 $inks[$j]
        Write-PlateLabel $headings[$j] $label $inks[$j] ($columns[$j]+16) 141
    }
    foreach($row in $cells){
        $key=$row.key; $y=$row.top
        Add-PlateFrame (Join-Path $frames ("${key}_crop.png")) $columns[0] $y
        Add-PlateFrame (Join-Path $previous "H2-$key.png") $columns[1] $y
        Add-PlateFrame (Join-Path $rightDir "$tag-$key.png") $columns[2] $y
        Write-PlateLabel $row.caption $caption $ink ($margin-2) ($y+$cellHeight+17)
        Write-PlateLabel $row.details $caption $cool $right ($y+$cellHeight+17) -AlignRight
    }
    Add-PlateRule $margin 2106 ($right-$margin) 2 $rule
    Write-PlateLabel '按双眼中心和眼距近似对齐。原片与模型实渲的光照、姿态有所不同。' $small $cool ($margin-2) 2140
    Write-PlateLabel '保留 V34 眼型' $small $accent $right 2140 -AlignRight
    $codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
    $quality=[Drawing.Imaging.EncoderParameters]::new(1)
    $resources.Add($quality)
    $quality.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]96)
    $canvas.Save($outputPath,$codec,$quality)
    Get-Item -LiteralPath $outputPath | Select-Object FullName,Length
} finally {
    foreach($resource in $resources){$resource.Dispose()}
    $g.Dispose()
    $canvas.Dispose()
}
