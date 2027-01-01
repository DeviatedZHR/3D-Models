[CmdletBinding()]
param([ValidateSet('C1','S2','H2')][string]$Candidate='C1')
# Compose existing frames only. No overlays, cropping, colour adjustments or retouching.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$branch=Split-Path -Parent $PSScriptRoot
$model=Split-Path -Parent $branch
$review=Join-Path $branch 'Review'
$frames=Join-Path $model '_work/shared/frames'
$preview=$Candidate -eq 'S2'
$outputPath=if($preview){Join-Path $branch 'Temp/plate-preview.jpg'}elseif($Candidate -eq 'H2'){Join-Path $review '基石少女-V55-H2-原片对照.jpg'}else{Join-Path $review '01-原片与脸发对照.jpg'}
$cell=612; $gap=16; $margin=42; $imgH=816
$width=2*$margin+3*$cell+2*$gap
$height=2116
$bg='#F4F6FA'; $ink='#182745'; $faint='#566885'; $bar='#CAD4E2'
$accent='#2366AE'; $teal='#056B68'
$canvas=[Drawing.Bitmap]::new($width,$height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g=[Drawing.Graphics]::FromImage($canvas)
$resources=[System.Collections.Generic.List[System.IDisposable]]::new()
function Resolve-PlateColor([string]$Hex) { [Drawing.ColorTranslator]::FromHtml($Hex) }
function New-PlateFont([string]$Family,[int]$Pixels,[string]$Style='Regular'){
    $font=[Drawing.Font]::new($Family,$Pixels,[Drawing.FontStyle]::$Style,[Drawing.GraphicsUnit]::Pixel)
    $resources.Add($font)
    return $font
}
function Write-PlateLabel([string]$Label,[Drawing.Font]$Font,[string]$Color,[int]$X,[int]$Y,[switch]$Right){
    $brush=[Drawing.SolidBrush]::new((Resolve-PlateColor $Color))
    try {
        if($Right){$X-=[int]$g.MeasureString($Label,$Font).Width}
        $g.DrawString($Label,$Font,$brush,[single]$X,[single]$Y)
    } finally {$brush.Dispose()}
}
function Add-PlateRule([int]$X,[int]$Y,[int]$Width,[int]$Height,[string]$Color){
    $brush=[Drawing.SolidBrush]::new((Resolve-PlateColor $Color))
    try {$g.FillRectangle($brush,$X,$Y,$Width,$Height)} finally {$brush.Dispose()}
}
function Add-PlateImage([string]$Path,[int]$X,[int]$Y){
    $img=[Drawing.Image]::FromFile($Path)
    $options=[Drawing.Imaging.ImageAttributes]::new()
    try {
        if([Math]::Abs($img.Width/$img.Height-0.75) -gt .0015){throw "Unexpected aspect ratio: $Path"}
        $options.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
        $g.DrawImage($img,[Drawing.Rectangle]::new($X,$Y,$cell,$imgH),0,0,$img.Width,$img.Height,[Drawing.GraphicsUnit]::Pixel,$options)
    } finally {$img.Dispose();$options.Dispose()}
}
try {
    $g.Clear((Resolve-PlateColor $bg))
    $g.SmoothingMode='AntiAlias'
    $g.InterpolationMode='HighQualityBicubic'
    $g.PixelOffsetMode='HighQuality'
    $g.TextRenderingHint='AntiAliasGridFit'
    $title=New-PlateFont 'Microsoft YaHei UI' 48 'Bold'
    $label=New-PlateFont 'Microsoft YaHei UI' 31 'Bold'
    $caption=New-PlateFont 'Microsoft YaHei UI' 26
    $small=New-PlateFont 'Microsoft YaHei UI' 24
    $id=New-PlateFont 'Segoe UI Semibold' 26
    $page=New-PlateFont 'Segoe UI Semibold' 30
    $right=$width-$margin
    $line=$width-2*$margin
    $col=@($margin,($margin+$cell+$gap),($margin+2*($cell+$gap)))
    Write-PlateLabel '基石少女  /  眼神与银发' $title $ink ($margin-4) 25
    $stamp=if($preview){'V55    /    S2    PREVIEW'}else{"V55    /    $Candidate                                  01"}
    Write-PlateLabel $stamp $page $accent $right 43 -Right
    Add-PlateRule $margin 112 $line 2 $bar
    $tags=@('原片参考','V54.1-B1  定档',"$Candidate  候选")
    $swatches=@($faint,$ink,$teal)
    for($j=0;$j -lt 3;$j++){
        Add-PlateRule $col[$j] 137 6 33 $swatches[$j]
        Write-PlateLabel $tags[$j] $label $swatches[$j] ($col[$j]+16) 131
    }
    $rows=@(
        @{name='open'; top=192; time='视频 6   /   6.30 秒'; note='眼睑弧度、虹膜金色与鬓发层次'},
        @{name='cross'; top=1094; time='视频 8   /   0.00 秒'; note='刘海分束、发顶高光与脸部轮廓'}
    )
    foreach($row in $rows){
        $key=$row.name; $y=$row.top
        Add-PlateImage (Join-Path $frames ("${key}_crop.png")) $col[0] $y
        Add-PlateImage (Join-Path $review "B1-$key.png") $col[1] $y
        Add-PlateImage (Join-Path $review "$Candidate-$key.png") $col[2] $y
        $base=$y+$imgH
        Write-PlateLabel $row.time $caption $ink ($margin-2) ($base+16)
        Write-PlateLabel $row.note $caption $faint $right ($base+16) -Right
    }
    Add-PlateRule $margin 1991 $line 2 $bar
    Write-PlateLabel '按双眼中心和眼距近似对齐原片。两版模型采用相同机位和灯光，原片的光照与姿势有所不同。' $small $faint ($margin-2) 2032
    Write-PlateLabel 'CYCLES   /   F171' $id $faint $right 2030 -Right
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
