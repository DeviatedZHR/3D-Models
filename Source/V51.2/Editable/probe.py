import sys,bpy,numpy as np,json
from pathlib import Path
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent;root=base.parents[1]
orig=dict(np.load(root/'V51/Temp/fit-O.npz'));fit=dict(np.load(base.parent/'Temp/fit-D1.npz'))
names=json.loads((root/'V49/Rig/Blender/names.json').read_bytes())
def co(m):
 c=np.empty([len(m.vertices),3],'f');m.vertices.foreach_get('co',c.ravel());return c
def st(o):
 return [(m.name,m.type,m.show_viewport)for m in o.modifiers]
for role in ['master','game']:
 bpy.ops.wm.open_mainfile(filepath=str(root/f'V50.1/Blender/{role}.blend'),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;sc.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 lst={};obs=[]
 for o in sc.objects:
  if o.type!='MESH':continue
  eo=o.evaluated_get(dg);M=np.array(eo.matrix_world);X=co(eo.data)
  x=X@M[:3,:3].T+M[:3,3]
  obs.append((o,co(o.data),x))
 for n,t in fit.items():
  if np.array_equal(t,orig[n]):continue
  rows=[]
  for o,x,q in obs:
   if len(x)==len(q)==len(t) and (role=='master' or o.name==n):
    err=np.round(np.max(abs(q-orig[n]))*1e3,5);raw=np.round(np.max(abs(x-orig[n]))*1e3,5)
    rows.append(dict(name=o.name,mesh=o.data.name,users=o.data.users,e=err,r=raw,m=st(o),native=o.name==names.get(n),invisible=o.hide_get(),view=o.hide_viewport,render=o.hide_render))
  lst[n]=sorted(rows,key=lambda r:r['e'])[:5]
 (base/f'{role}-matches.json').write_text(json.dumps(lst,ensure_ascii=False,indent=1,default=float),'utf8')
