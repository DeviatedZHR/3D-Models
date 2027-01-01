"""Verify switch isolation and the Geometry Nodes fractional-frame path."""
import bpy,json,sys,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import split,collar,pack
ff,dd=split.collect()
mapping=json.loads((p/'names.json').read_text('utf8'))
report={}
names=[pack.GC,pack.GT,pack.GW,pack.GS]
def which(n):
 k=int(n[-4:])
 return pack.GC if k==947 else pack.GS if k in (944,946) else pack.GW if k in (938,939,941,942) else pack.GT
for role in ['游戏运行版','制作母版']:
 G='游戏' in role
 src=next(p.parent.glob('*'+role+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith(('01','40')))
 c=s.objects[pack.CONTROL]
 def pts(keys):
  for k in names:c[k]=float(k in keys)
  c.update_tag();bpy.context.view_layer.update()
  return {n:collar.world(s.objects[n if G else mapping[n]])for n in dd}
 details=[]
 for f,t in [(893,.5),(1062,.25),(1192,.75),(1344,.5)]:
  s.frame_set(f,subframe=t)
  a=pts([]);b=pts(names);i=np.flatnonzero(ff==f)[0]
  drift=float(max(np.linalg.norm(b[n]-a[n]-((1-t)*d[i]+t*d[i+1]),axis=-1).max() for n,d in dd.items() if n!='Game_0947')*1000)
  assert drift<.002
  keyerr={}
  for k in names:
   x=pts([k]);dev=float(max(np.linalg.norm(x[n]-(b[n] if which(n)==k else a[n]),axis=-1).max()for n in x)*1000)
   assert dev<.002
   keyerr[k]=dev
  details.append(dict(time=f+t,offgroup_mm=keyerr,linear_mm=drift))
 report[role]=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),details=details)
 print(role,details,flush=True)
(p/'switches.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
