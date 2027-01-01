import bpy,re,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((base.parent/'V56/Blender').glob('*.blend'))),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s
s.frame_set(354)
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
obj={re.sub(r'\.\d{3}$','',o.name[5:]):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / ')}
def geo(k):
 o=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=o.data;v=np.empty((len(m.vertices),3),'f');t=np.empty((len(m.loop_triangles),3),'i')
 m.vertices.foreach_get('co',v.ravel());m.loop_triangles.foreach_get('vertices',t.ravel())
 return v.astype(float),t
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def f(v):return np.round(v*1000,2)
groups=['0935','0936','0972','0941','0942','0938','0939']

exec((base/'Tools/cuff.py').read_text('utf-8-sig').replace('.0096','.0082'))
print(install_cuff(s))
result=[]
args=sys.argv[sys.argv.index('--')+1:]
samples=list(map(int,args))if args else [354,870,905,1045,1219,1220,1238,1270,1333,1373,1470,1550,1690,1782]
for frame in samples:
 s.frame_set(frame)
 q={k:geo(k)for k in groups}
 t={k:tree(*vals)for k,vals in q.items()}
 row={}
 for k,armK,rim in [('0935','0938','0941'),('0936','0939','0942')]:
  for a,b in [(k,'0972'),(armK,'0972'),(rim,'0972'),(k,armK),(k,rim)]:
   pairs=t[a].overlap(t[b])
   if pairs:row[a+'/'+b]=len(pairs)
 print('frame',frame,row,flush=True)
 result.append(dict(frame=frame,hits=row))
(base/'Audit'/('cuff4-'+str(samples[0])+'.json')).write_text(json.dumps(result,indent=1),'utf8')



