from pathlib import Path
import hashlib,zipfile,ast
R=Path(__file__).resolve().parent
store={}
for i in ('README.md transfer.py prepare.py make_guard.py mid.py proxy.py pose.py bands.py third.py nedoRibbon.py zozo.py ppf-run.ps1 sleeves.py weldmask.py extract.py candidate.py config.json motion.py analyse.py verify.py metrics.py extra.py seek.py seek2.py sweep.py sweep2.py checkSleeves.py studio.py film.py viewer.in gallery.py initial.py').split():
 p=R/i
 if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'))
 store[i]=p
for i in ['fit','motion','masks','0938_seam','0939_seam','0938_rwt','0939_rwt','out_rwt']:store['Temp/'+i+'.npz']=R/'Temp'/(i+'.npz')
for i in ['ppfFlow','ppfB','ppfSoft','silk1','silk2']:
 store['Actual/'+i+'.npz']=R/'Temp'/('ppf'if i.startswith('ppf')else '')/(i+'.npz')
for p in (R/'Results').glob('*'):
 if p.suffix not in ['.csv','.json']or p.name.startswith(('T3_','B1_')):continue
 store['Results/'+p.name]=p
for i in ['rwt4','build3','ppfFlow','silk1','silk2','extra3','seek2','weld']:
 p=R/'Temp'/(i+'.log');store['Records/'+p.name]=p
out=R/'基石少女-V54.1-B1-插件试验与复测.zip'
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 lines=[]
 for s,p in store.items():
  z.write(p,s);lines.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+s)
 z.writestr('SHA256SUMS.txt','\n'.join(lines)+'\n')
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None
 for i,p in store.items():assert z.read(i)==p.read_bytes()
 print(len(z.namelist()),out.stat().st_size)
