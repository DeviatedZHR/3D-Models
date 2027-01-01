[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$review = Join-Path (Split-Path -Parent $PSScriptRoot) 'Review'
$sources = Join-Path $review 'Sources'
$ink = '#142844'
$ice = '#BFDFFF'
$paper = '#F4F7FB'
$accent = '#195FAD'
$cool = '#4A617D'
$gold = '#FFDA87'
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
function New-CompareSheet([string]$Subject,[string]$FileName,[int]$CellWidth,[array]$Rows,[string]$Note) {
    $outputPath = Join-Path $review $FileName
    $margin = 48
    $gap = 18
    $width = 2*$margin + 3*$cellWidth + 2*$gap
    $right = $width - $margin
    $lefts = @($margin, ($margin+$cellWidth+$gap), ($right-$cellWidth))
    $bottom = 120
    foreach ($row in $Rows) { $bottom += 96 + $row.Height + 80 }
    $height = $bottom + 130
    $canvas = [Drawing.Bitmap]::new($width,$height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $g = [Drawing.Graphics]::FromImage($canvas)
    $resources = [System.Collections.Generic.List[System.IDisposable]]::new()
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
    Write-PlateLabel 'V55.4   /   M1' $version $white $right 36 -AlignRight
    $y = 120
    foreach ($row in $Rows) {
        $cellHeight = $row.Height
        foreach ($i in 0..2) {
            $col = $row.Cells[$i]
            $tint = if ($col.Kind -eq 'M1') { $blue } elseif ($col.Kind -eq 'L1') { $navy } else { $slate }
            $g.FillRectangle($tint,$lefts[$i],($y+32),6,36)
            Write-PlateLabel $col.Label $head $tint ($lefts[$i]+17) ($y+24)
            Add-PlateFrame (Join-Path $review $col.Source) $lefts[$i] ($y+96)
            Write-PlateLabel $col.Detail $detail $slate ($lefts[$i]-3) ($y+96+$cellHeight+16)
        }
        $y += 96 + $cellHeight + 80
        $g.FillRectangle($rule,$margin,$y,($right-$margin),2)
    }
    Write-PlateLabel $Note $small $slate ($margin-2) ($bottom+18)
    Write-PlateLabel 'V34 眼型    /    L1 发型' $small $blue $right ($bottom+18) -AlignRight
    Write-PlateLabel '动作改编自 © 2022 Bandai Namco Research Inc.    ·    CC BY-NC 4.0    ·    creativecommons.org/licenses/by-nc/4.0/' $small $slate ($margin-2) ($bottom+65)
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

}
$wave = @{
    Height=1160
    Cells=@(
        @{ Kind='L1'; Label='L1    /    原挥手    ·    F085'; Source='Sources/L1-wave.png'; Detail='上臂抬高，肘部接近肩线' },
        @{ Kind='M1'; Label='M1    /    向外挥手    ·    F208'; Source='M1-out.png'; Detail='屈肘抬手，掌心朝前' },
        @{ Kind='M1'; Label='M1    /    向内回摆    ·    F216'; Source='M1-in.png'; Detail='观察前臂回摆和手腕转向' }
    )
}
$mid = @{
    Height=1200
    Cells=@(
        @{ Kind='REF'; Label='视频 8    /    2.875 秒'; Source='Sources/ref-8_2.875.png'; Detail='原片抬手，供服饰颜色和明暗参考' },
        @{ Kind='L1'; Label='L1    /    原版站姿'; Source='Sources/L1-mid.png'; Detail='对照肩颈、胸扣和白裙褶面' },
        @{ Kind='M1'; Label='M1    /    同机位站姿'; Source='M1-mid.png'; Detail='暖色补光、银饰亮边与月白领巾' }
    )
}
$body = @{
    Height=1332
    Cells=@(
        @{ Kind='L1'; Label='L1    /    全身'; Source='Sources/L1-full.png'; Detail='原发型与深蓝外套' },
        @{ Kind='M1'; Label='M1    /    全身'; Source='M1-full.png'; Detail='观察四肢肤色和腰后光羽渐变' },
        @{ Kind='M1'; Label='M1    /    欠身致意'; Source='M1-bow.png'; Detail='观察肩颈、躯干和双脚的配合' }
    )
}
New-CompareSheet -Subject '挥手时的肘、腕与掌心' -FileName '基石少女-V55.4-挥手对照.jpg' -CellWidth 960 -Rows @($wave) -Note '三图取自同一机位。M1 取双手挥手动捕的右臂片段，重定向为单手问候。'
New-CompareSheet -Subject '全身色彩与姿态' -FileName '基石少女-V55.4-全身对照.jpg' -CellWidth 900 -Rows @($mid,$body) -Note '参考画面未拍到完整脚部。原片与模型的姿态、光照和透视有所不同。'
