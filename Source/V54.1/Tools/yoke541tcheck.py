import numpy as np,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R.parent/'V53.16';T=R/'Temp'
sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
import b16
sys.path.insert(0,str(R/'Tools'))
import yoke541take as yoke541
bpy=b16.bpy;make=b16.activate;C=bpy.context;dg=C.evaluated_depsgraph_get
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(sc for sc in bpy.data.scenes if sc.get('trial')=='A1');make(s,171);o=b16.ids(s)
print('old',[[a.name,a.data_type,a.domain]for a in o['Dress'].data.attributes],flush=True)
yoke541.apply(s,o);C.view_layer.update()

from mathutils.bvhtree import BVHTree
from b16 import geom,hits,selfcheck,tree
out=[];verts=[]
for f in ([37,171,0,130,150,160,16.625,16.75,80,42] if 'quick' in sys.argv else range(172)):
 s.frame_set(int(f),subframe=f-int(f));graph=dg()
 p,t=geom(o['Dress'],graph);verts.append(p);b=tree(p,t);idx=selfcheck(b,t)
 row=dict(f=f,self=len(idx))
 for key in ['0972','0940','0937','Facing','0938','0939','0943']:
  x,y=geom(o[key],graph);z=hits(b,tree(x,y));row[key]=len(z)
  if len(z):print(key,f,len(z),z[:5],t[np.asarray(z[:6])[:,0]],flush=True)
 out.append(row)
 if len(idx) or f%20==0:print(str(row),flush=True)
 if f in [171,37]:np.savez(T/f'yoke541-{int(f)}.npz',p=p,t=t)
(R/'Audit'/('yoke541quick.json' if 'quick'in sys.argv else 'yoke541current.json')).write_text(json.dumps(out))
np.savez(T/'yoke541current_dress.npz',p=np.array(verts,'f'),f=t)
