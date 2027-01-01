from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1];old=root.parent/'V53.15'
for code in ['show15.py','showLow.py','showShoulder.py','showOcc.py']:
 s=(old/'Tools'/code).read_text('utf8')
 s=s.replace('C1','D1').replace('B1','C1').replace('V53.15','V53.16').replace('V53.14','V53.15').replace('from b15 import','from b16 import').replace('get15','get16').replace('cuts15','cuts16')
 s=s.replace("V53.15'/'Temp/showTargetsC1.npz","V53.14'/'Temp/showTargetsB1.npz").replace("base/'Temp/showTargetsC1.npz'","R.parent/'V53.14/Temp/showTargetsB1.npz'")
 (root/'Tools'/code.replace('15','16')).write_text(s,'utf8')
for ref in ['D','X']:
 for p in (old/'Review').glob(f'show{ref}-j*.webp'):shutil.copyfile(p,root/'Review'/p.name)
 p=old/f'Temp/showJacket{ref}.json';shutil.copyfile(p,root/'Temp'/p.name)
for base in ('showLow','showShoulder','showOcc','showUpper'):
 p=old/'Audit'/(base+'C1.json');shutil.copyfile(p,root/'Audit'/p.name)
