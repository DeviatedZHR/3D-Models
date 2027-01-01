$ErrorActionPreference='Stop'
$rootPath=(Resolve-Path "$PSScriptRoot/..").Path
python -B "$PSScriptRoot/print541.py"
if ($LASTEXITCODE -ne 0){throw 'source'}
$page=(Resolve-Path "$rootPath/Temp/receipt541.html").Path
$pdf="$rootPath/Delivery/基石少女-V54.1-验收报告与八张对照图.pdf"
$job=Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -WindowStyle Hidden -ArgumentList @('--headless=new','--no-pdf-header-footer','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--virtual-time-budget=2100',('--user-data-dir="'+$rootPath+'/Temp/pdfCheck"'),('--print-to-pdf="'+$pdf+'"'),([uri]$page).AbsoluteUri) -PassThru
if(!$job.WaitForExit(45000)){throw 'timeout'}
Get-Item -LiteralPath $pdf|Select-Object Name,Length
pdftoppm -scale-to 620 -png $pdf "$rootPath/Temp/confirm"
python -B -c "import fitz,glob; d=fitz.open(glob.glob('Delivery/*.pdf')[0]);print(len(d),[(len(p.get_text()),len(p.get_images()),round(max([0]+[v[3] for v in p.get_text('blocks') if v[1]<820])))for p in d])"
