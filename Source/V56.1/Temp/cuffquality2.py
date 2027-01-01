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

d=dict(np.load(base/'Temp/cuffprobe.npz'))
exec((base/'Tools/cuff.py').read_text('utf-8-sig').replace('.0096','.0082'));install_cuff(s)
out={}
def geom(x,t):
 a,b,c=np.moveaxis(x[t],1,0);n=np.cross(b-a,c-a);area=np.linalg.norm(n,axis=1)
 return n/np.maximum(1.e-11,area[:,None]),area
for frame in [int(k[5:]) for k in d if k.startswith('0935_')]:
 s.frame_set(frame)
 for k in ('0935','0936','0941','0942','0938','0939'):
  v,t=geo(k);u=d[k+'_'+str(frame)];src,area=geom(u,t);dst,ab=geom(v,t)
  sup=area>1.e-9
  if frame==1220 and k=='0942':
   i=np.argmin(np.sum(src*dst,1));ids=t[i];print('critical',i,ids,area[i]*1e6,f(u[ids]),f(v[ids]-u[ids]),src[i]@dst[i])
  z=out.setdefault(k,[])
  z.append([frame,round(np.max(np.linalg.norm(u-v,axis=1))*1000.,4),int((np.linalg.norm(u-v,axis=1)>1.e-5).sum()),int(((np.sum(src*dst,1)<0)&sup).sum()),round(np.min(ab[sup]/area[sup]),3),round(np.max(ab[sup]/area[sup]),3)])
for k,r in out.items():
 a=np.array(r);print(k,'max',np.max(a,0),'min',np.min(a,0))
(base/'Audit/cuffquality2.json').write_text(json.dumps({'fields':['frame','peak_mm','changed_vertex_count','flipped','min_area_ratio','max_area_ratio'],'frames':out},indent=1),'utf8')


