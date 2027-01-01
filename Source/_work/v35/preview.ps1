$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Set-Location -LiteralPath $PSScriptRoot
$enc=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object { $_.MimeType -eq 'image/jpeg' }
$quality=[Drawing.Imaging.EncoderParameters]::new(1)
$quality.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]91)
function MakePreview([string]$n) {
 $out="preview/"+$n.Substring(0,$n.Length-4)+'.jpg'
 [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName([IO.Path]::Combine($PSScriptRoot,$out)))
 $im=[Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $n))
 $b=[Drawing.Bitmap]::new($im.Width,$im.Height)
 $g=[Drawing.Graphics]::FromImage($b)
 $g.Clear([Drawing.ColorTranslator]::FromHtml('#35455D'))
 $g.DrawImageUnscaled($im,0,0)
 $b.Save([IO.Path]::Combine($PSScriptRoot,$out),$enc,$quality)
 $im.Dispose();$g.Dispose();$b.Dispose()
}
foreach ($d in 'views/Perlica','views/PMX','views/V35','views/layer','views/V34','views/V35_N','views/V34_N','views/V35_R','views/V34_R','views/V35_C','views/V34_C','views/orbit','views/beauty','plates'){
 if(Test-Path -LiteralPath $d){
 foreach($f in Get-ChildItem -LiteralPath $d -Filter *.png){
  $tmp=Join-Path ('preview/'+$d) ($f.BaseName+'.jpg')
  if((-not (Test-Path $tmp)) -or ((Get-Item $tmp).LastWriteTime -lt $f.LastWriteTime)){MakePreview ($d+'/'+$f.Name)}
 }
 }
}
$quality.Dispose()