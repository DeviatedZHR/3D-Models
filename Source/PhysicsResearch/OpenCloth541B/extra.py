"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
import sys
tag=sys.argv[-1];p=next(root.glob('*-'+tag+'.blend'))
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert tag!='B1' or sha=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
names.update({u:'K2 / '+u+'.'for u in '0938 0939 0937 0943 0941 0942 0948 0949 0950 0952 0954 0958 0000 0009 0010'.split()})
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
objects['rim']=next(o for o in s.objects if '白裙折边'in o.name)
objects['facing']=next(o for o in s.objects if 'Facing'in o.name)
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]

import sys,json
sys.path.insert(0,str(root))
from verify import tree,frame
import csv
src={k:dict(np.load(dest/(k+'.npz')))for k in objects}
obs={k:next(o for o in s.objects if o.type=='MESH'and k in o.name and not o.hide_render) for k in ['Metal','Seat','Pin']}
print([o.name for o in obs.values()],flush=True)
print('libs',len(bpy.data.libraries),'unpacked texture names',[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file])
assert not bpy.data.libraries
wr=[]
for i in range(172):
 s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get()
 row={'frame':i}
 data={k:read(objects[k],dg)[:2]for k in ['in','rim','0948','0950','0938','0939','0943','0941','0942','0009','0010']}
 ext={k:tree(*read(o,dg)[:2])for k,o in obs.items()}
 for k in ['0948','0950']:
  n=tree(*data[k]);v=src[k]['p'][i];f=frame(src[k]['f'],i);b=tree(v,f)
  for g,t in ext.items():
   row[k+g]=len(n.overlap(t))-len(b.overlap(t))
  idx=src[k]['p'][-1,:,2]>1250
  row[k+'_pin']=float(np.linalg.norm(data[k][0][idx]-v[idx],axis=1).max())
 ids=np.nonzero(src['rim']['p'][-1,:,2]<910)[0]
 def calc(p,t):return np.array([t.find_nearest(p[j])[3] for j in ids])
 d=calc(data['rim'][0],tree(*data['in']));ori=calc(src['rim']['p'][i],tree(src['in']['p'][i],frame(src['in']['f'],i)))
 row.update(rimOld=float(ori.max()),rimNew=float(d.max()),rimChange=float(abs(d-ori).max()))
 for k in ['0938','0939']:
  v,t=data[k];v0=src[k]['p'][i];f=frame(src[k]['f'],i)
  pins=np.zeros(len(v),bool)
  for j in ['0943','0941','0942']:
   b=tree(*data[j])
   for n,x in enumerate(v0):
    if b.find_nearest(x,1.)[3] is not None:pins[n]=True
  row[k+'_anchor']=float(np.linalg.norm(v[pins]-v0[pins],axis=1).max(initial=0))
  row[k+'_n']=int(pins.sum())
 for k in ['0943','0009','0010','0941','0942']:
  row[k+'_exact']=int(np.array_equal(data[k][0],src[k]['p'][i]))
 wr.append(row)
with (root/'Results'/('extras'+tag+'.csv')).open('w',newline='')as fp:
 w=csv.DictWriter(fp,fieldnames=list(wr[0]));w.writeheader();w.writerows(wr)
print([(k,min(x[k]for x in wr),max(x[k]for x in wr))for k in wr[0]])