$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$base=Split-Path -Parent $PSScriptRoot
$review=Join-Path $base 'Review'
$raw=Join-Path (Split-Path -Parent $base) '_work/shared/frames'
$pack=[ordered]@{}
$codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$quality=[Drawing.Imaging.EncoderParameters]::new(1)
$quality.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]95)
function Add-FrameForComparison([string]$id,[string]$path){
 $frame=[Drawing.Image]::FromFile($path)
 $buffer=[IO.MemoryStream]::new()
 try{
  $frame.Save($buffer,$codec,$quality)
  $pack[$id]='data:image/jpeg;base64,'+[Convert]::ToBase64String($buffer.ToArray())
 }finally{$buffer.Dispose();$frame.Dispose()}
}
foreach($n in 'open cross mid closed self front profile back portrait full wave reach seat smile other reverse'.Split(' ')){
 foreach($tag in @('B1','R0','C1','H2')){
  Add-FrameForComparison "$tag-$n" (Join-Path $review "$tag-$n.png")
 }
 if($n -in @('open','cross','mid','closed','self')){
  $src=if($n -eq 'mid'){'halfref.png'}else{"$($n)_crop.png"}
  Add-FrameForComparison "ref-$n" (Join-Path $raw $src)
 }
}
$quality.Dispose()
$movie=Join-Path $review '基石少女-V55-H2-动态对照.mp4'
$pack['movie']='data:video/mp4;base64,'+[Convert]::ToBase64String([IO.File]::ReadAllBytes($movie))
$page=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'gallery.html'))
$out=Join-Path $review '基石少女-V55-脸发对照.html'
[IO.File]::WriteAllText($out,$page.Replace('__MEDIA__',($pack | ConvertTo-Json -Compress)),[Text.UTF8Encoding]::new($false))
Get-Item -LiteralPath $out | Select-Object Name,Length
