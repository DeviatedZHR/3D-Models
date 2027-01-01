from pathlib import Path
import zipfile,ast,hashlib
R=Path(__file__).resolve().parent
files={}
for file in ('README.md ppf-run.ps1 report.html.in extract.py prepare.py register.py proxy.py mid.py third.py inspect_proxy.py nedo.py zozo.py verify.py decor.py zone.py sweep.py make_guard.py smooth.py pose.py build.py reopen.py paths.py sub.py dense.py timing.py edgecheck.py section.py summarize.py report.py pack.py').split():
 p=R/file
 if file.endswith('.py'):ast.parse(p.read_text('utf8'))
 files[file]=p
for p in (R/'Results').glob('*'):
 if p.is_file() and p.suffix in ['.csv','.json']:files['Results/'+p.name]=p
for k in ['fit','pose']:
 files['Temp/'+k+'.npz']=R/'Temp'/(k+'.npz')
for k in ['ppfFree','ppfG','ppfH','ppfS','ppfThird','nedoFree','nedoG','nedoH','nedoThird','nedoFull']:
 p=R/'Temp'/('ppf' if k.startswith('ppf') else '')/(k+'.npz')
 files['Actual/'+p.name]=p if p.exists() else R/'Actual'/p.name
out=R/'基石少女-V54.1-开源布料试验记录.zip'
lines=[]
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for key,p in files.items():
  z.write(p,key)
  lines.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+key)
 z.writestr('SHA256SUMS.txt','\n'.join(lines)+'\n')
with zipfile.ZipFile(out,'r')as z:
 assert z.testzip()is None
 for k,p in files.items():assert z.read(k)==p.read_bytes()
 print(out,len(z.namelist()),out.stat().st_size)
