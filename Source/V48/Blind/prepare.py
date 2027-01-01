"""Freeze the V47 supplementary tracks and prepare the Blind metadata. No held-out source is evaluated here."""
from pathlib import Path
import json,hashlib,shutil,sys
P=Path(__file__).resolve().parent
Q=P.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def base():
 rows=[]
 (P/'control').mkdir(exist_ok=True)
 for k,name,role,src,c in [('overhead','双腕过头 · 合成压力','supplement','Overhead/overhead.bin','Overhead/control/overhead.npz'),('wrist','矮凳坐起 · 腕部 IK 对照','comparison','Research/IK/seat-ik-test.bin','Motion/control/seat.npz')]:
  dest=P/(k+'.bin');ctrl=P/'control'/(k+'.npz')
  shutil.copyfile(Q/src,dest);shutil.copyfile(Q/c,ctrl)
  assert dest.stat().st_size%(4*7*156)==0
  rows.append(dict(id=k,label=name,frames=dest.stat().st_size//(4*7*156),fps=24,split=role,source=src,sha256=sha(dest),controlSource=c,controlSHA256=sha(ctrl),controlMode='original_unmodified_controls'if k=='wrist'else'original'))
 return rows
def write(rows):
 (P/'clips.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 if (P/'clips.json').exists():raise FileExistsError('clips.json exists')
 write(base())

