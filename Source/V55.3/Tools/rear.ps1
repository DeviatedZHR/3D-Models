[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$review = Join-Path (Split-Path -Parent $PSScriptRoot) 'Review'
$sources = Join-Path $review 'Sources'
$outputPath = Join-Path $review '基石少女-V55.3-发型对照.jpg'
$subject = '发束轮廓与逆光'
$labels = @('V55.1-F1    原发型', 'V55.2-R1    侧后发束与逆光', 'V55.3-L1    F1 发型与 R1 逆光')
$cellHeight = 840
$rows = @(
    @{ key='other'; caption='斜前方    /    38°'; detail='冠顶亮边、鬓发弧度与颈侧留白' },
    @{ key='sweep'; caption='侧后方    /    119°'; detail='后脑外轮廓、耳后层次与发尾收束' }
)
$note = '各行使用同一机位。对比左、右两列看逆光变化，对比中、右两列看发束轮廓。'
$tagline = 'L1 沿用 F1 发型'

# Keep full source frames intact. All lettering goes outside the picture area.
$margin = 48
$gap = 18
$cellWidth = 756
$width = 2*$margin + 3*$cellWidth + 2*$gap
$right = $width - $margin
$first = 216
$rowHeight = $cellHeight + 92
$bottom = $first + 2*$rowHeight
$height = $bottom + 86
$lefts = @($margin, ($margin+$cellWidth+$gap), ($right-$cellWidth))

$ink = '#142844'
$ice = '#BFDFFF'
$paper = '#F4F7FB'
$accent = '#195FAD'
$cool = '#4A617D'
$gold = '#FFDA87'
$canvas = [Drawing.Bitmap]::new($width,$height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [Drawing.Graphics]::FromImage($canvas)
$resources = [System.Collections.Generic.List[System.IDisposable]]::new()
function New-PlateBrush([string]$Color) {
    $b = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($Color))
    $resources.Add($b)
    return $b
}
function New-PlateFont([int]$Pixels,[string]$Style='Regular',[string]$Family='Microsoft YaHei UI') {
    $f = [Drawing.Font]::new($Family,$Pixels,[Drawing.FontStyle]::$Style,[Drawing.GraphicsUnit]::Pixel)
    $resources.Add($f)
    return $f
}
function Write-PlateLabel([string]$Label,[Drawing.Font]$Font,[Drawing.Brush]$Brush,[int]$X,[int]$Y,[switch]$AlignRight) {
    $measure = [int][Math]::Ceiling($g.MeasureString($Label,$Font).Width)
    if ($AlignRight) { $X -= $measure }
    if ($X -lt 0 -or ($X+$measure) -gt $width) { throw "Label outside page: $Label" }
    $g.DrawString($Label,$Font,$Brush,[single]$X,[single]$Y)
}
function Add-PlateStar([int]$X,[int]$Y,[int]$Radius,[Drawing.Brush]$Brush) {
    [Drawing.PointF[]]$points = foreach ($i in 0..7) {
        $r = if ($i%2 -eq 0) { $Radius } else { 0.28*$Radius }
        $rad = $i * [Math]::PI/4
        [Drawing.PointF]::new(($X+0.77*$r*[Math]::Cos($rad)),($Y+$r*[Math]::Sin($rad)))
    }
    $g.FillPolygon($Brush,$points)
}
function Add-PlateFrame([string]$Path,[int]$X,[int]$Y) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing image: $Path" }
    $im = [Drawing.Image]::FromFile($Path)
    $opts = [Drawing.Imaging.ImageAttributes]::new()
    try {
        if ($im.Width*$cellHeight -ne $im.Height*$cellWidth) { throw "Unexpected aspect ratio: $Path" }
        $opts.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
        $rect = [Drawing.Rectangle]::new($X,$Y,$cellWidth,$cellHeight)
        $g.DrawImage($im,$rect,0,0,$im.Width,$im.Height,[Drawing.GraphicsUnit]::Pixel,$opts)
    } finally { $opts.Dispose(); $im.Dispose() }
}
try {
    $g.Clear([Drawing.ColorTranslator]::FromHtml($paper))
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    $g.SmoothingMode = 'AntiAlias'
    $g.TextRenderingHint = 'AntiAliasGridFit'
    $navy = New-PlateBrush $ink
    $white = New-PlateBrush '#F6FAFF'
    $blue = New-PlateBrush $accent
    $slate = New-PlateBrush $cool
    $pale = New-PlateBrush $ice
    $amber = New-PlateBrush $gold
    $rule = New-PlateBrush '#CBD8E7'
    $title = New-PlateFont 51 'Bold'
    $subtitle = New-PlateFont 40
    $head = New-PlateFont 35 'Bold'
    $version = New-PlateFont 34 'Regular' 'Segoe UI Semibold'
    $caption = New-PlateFont 30 'Bold'
    $detail = New-PlateFont 30
    $small = New-PlateFont 27
    $g.FillRectangle($navy,0,0,$width,120)
    Add-PlateStar ($margin+21) 62 28 $amber
    Add-PlateStar ($margin+45) 38 11 $pale
    Write-PlateLabel '基石少女' $title $white ($margin+68) 24
    $g.FillRectangle((New-PlateBrush '#506D8D'),($margin+321),39,2,43)
    Write-PlateLabel $subject $subtitle $pale ($margin+352) 32
    Write-PlateLabel 'V55.3   /   L1' $version $white $right 36 -AlignRight
    $colors = @($slate,$navy,$blue)
    foreach ($j in 0..2) {
        $g.FillRectangle($colors[$j],$lefts[$j],152,6,36)
        Write-PlateLabel $labels[$j] $head $colors[$j] ($lefts[$j]+17) 144
    }
    foreach ($i in 0..1) {
        $row = $rows[$i]
        $y = $first + $i*$rowHeight
        $k = $row.key
        Add-PlateFrame (Join-Path $sources "F1-$k.png") $lefts[0] $y
        Add-PlateFrame (Join-Path $sources "R1-$k.png") $lefts[1] $y
        Add-PlateFrame (Join-Path $review "L1-$k.png") $lefts[2] $y
        $line = $y + $cellHeight + 17
        Write-PlateLabel $row.caption $caption $navy ($margin-3) $line
        Write-PlateLabel $row.detail $detail $slate $right $line -AlignRight
    }
    $g.FillRectangle($rule,$margin,$bottom,($right-$margin),2)
    Write-PlateLabel $note $small $slate ($margin-2) ($bottom+24)
    Write-PlateLabel $tagline $small $blue $right ($bottom+24) -AlignRight
    $codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
    $quality = [Drawing.Imaging.EncoderParameters]::new(1)
    $resources.Add($quality)
    $quality.Param[0] = [Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]97)
    $canvas.Save($outputPath,$codec,$quality)
    Get-Item -LiteralPath $outputPath | Select-Object FullName,Length
} finally {
    foreach ($r in $resources) { $r.Dispose() }
    $g.Dispose()
    $canvas.Dispose()
}
