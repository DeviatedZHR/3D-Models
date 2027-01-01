"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=root/'B1-source.blend'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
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
from sleeves import bind
from verify import tree,selfhit,frame
import csv
keys=['0938','0939']
data={k:dict(np.load(dest/(k+'.npz')))for k in keys+['body','in','out','0943','0941','0942','0937','0000','0954','0958']}
def edges(f):return np.unique(np.sort(np.vstack([f[:,[j,j-1]]for j in range(3)]),axis=1),axis=0)
def length(v,e):return np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=-1)
def load(k,i):return data[k]['p'][i],frame(data[k]['f'],i)
def lines(k,i):
 v,f=load(k,i);sv,fs=load(k,171);e=edges(fs);rest=length(sv,e)
 ok=(rest>3.)&(sv[e,2].mean(1)>1100)
 return e[ok],rest[ok],v
rows=[]
frames=[0,13,25,37,46,60,71,85,99,112,124,130,145,160,171]
obs={i:{k:tree(*load(k,i)) for k in data if k not in keys} for i in frames}
trials=[('base','all',0,28)]+[(mode+str(mm),mode,.15,mm)for mm in [28,12] for mode in ['elbow','upper','cap','back','front']]
E={k:lines(k,171)[:2] for k in keys}
for label,kind,amount,dist in trials:
 for k in keys:num=bind(objects[k],k,kind,amount,dist)
 for i in frames:
  s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get()
  for k in keys:
   v,f,_=read(objects[k],dg);v0,f0=load(k,i)
   if len(v)!=len(v0):print('weld',label,k,i,len(v));continue
   e,l=E[k];d=length(v,e)/l;err=np.linalg.norm(v-v0,axis=1)
   b=tree(v,f)
   row=dict(trial=label,k=k,i=i,p95=np.percentile(d,95),p99=np.percentile(d,99),high=(d>1.2).sum(),log=np.mean(np.square(np.log(d.clip(.001)))),mx=err.max(),bad=selfhit(b,f))
   for j,tr in obs[i].items():row[j]=len(b.overlap(tr))
   rows.append(row)
 print(label,len(rows),flush=True)
 with (root/'Results'/'masked.csv').open('w',newline='') as fp:
  wr=csv.DictWriter(fp,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)