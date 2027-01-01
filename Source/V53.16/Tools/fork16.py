from pathlib import Path
from shutil import copyfile
root=Path(__file__).resolve().parents[1]
old=root.parent/'V53.15'
for name in ['gl15.py','cutmesh15.py','cutprobe15.py','cutmap15.py','cuts15.py','cuts15.txt','showFilm.py','showStudio.py','live15.py','details15.py','checkpage.ps1','showUpper.py','jump15.py','cutreport15.py','cutreport15.ps1']:
 s=(old/'Tools'/name).read_text('utf8')
 s=s.replace('C1','D1').replace('B1','C1').replace('V53.15','V53.16').replace('V53.14','V53.15').replace('from b15 import','from b16 import').replace('get15','get16')
 for k in ('cutmesh','cutprobe','cutmap','cuts','cutreport','cutReview','cutPage','jump','cross','front','stand','back','squat','contact','gray','rise','rear','leaving','sitting','upper','cross','oblique','inner','hug','lift','gl','live','details'):
  s=s.replace(k+'15',k+'16')
 if name=='showStudio.py':s=s.replace("from b14 import get14","from b16 import get16")
 if name=='jump15.py':s=s.replace("else temp/'disk'","else prior/'Temp'")
 if name=='showUpper.py':s=s.replace("V53.15/Temp/showTargetsC1","V53.14/Temp/showTargetsB1")
 (root/'Tools'/name.replace('15.','16.')).write_text(s,'utf8')
for p in (old/'Temp').glob('cuts15*.json'):
 if p.stem[6:]in ('C1','D','X'):copyfile(p,root/'Temp'/p.name.replace('cuts15','cuts16'))
for pat in ('showJC1.json','showTorsoC1.json','showJacketC1.json','cutMapC1.json'):
 copyfile(old/'Temp'/pat,root/'Temp'/pat)
for p in (old/'Audit').glob('cuts15*.json'):
 if p.stem[6:] in ('C1','signedC1','D','X'):copyfile(p,root/'Audit'/p.name.replace('cuts15','cuts16'))
for p in (old/'Review').glob('showC1*.webp'):copyfile(p,root/'Review'/p.name)
for p in (old/'Review').glob('C1-*.webp'):copyfile(p,root/'Review'/p.name)
