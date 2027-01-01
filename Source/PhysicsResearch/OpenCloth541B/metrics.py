"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
import sys
tag=sys.argv[-4];part=int(sys.argv[-3]);parts=int(sys.argv[-2]);step=int(sys.argv[-1])
p=root/'B1-source.blend' if tag=='B1' else next(root.glob('*-'+tag+'.blend'))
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

import csv
from verify import tree, selfhit,points
t0=time.perf_counter()
R=root/'Results'; assert len(objects['0009'].data.vertices)==220
# A frame contains original garment surfaces including folded backs and the rig's existing attached seams.
keys=list(objects)
base={k:dict(np.load(dest/(k+'.npz')))for k in keys}
arms=['0938','0939'];silk=['0948','0950'];affected=arms+silk+['out','in','side','rim','turn','mid','flap']
others=['body','short','0943','0937','0941','0942','0949','0952','0954','0958','0000','facing']
def edges(f):return np.unique(np.sort(np.vstack([f[:,[j,j-1]]for j in range(3)]),axis=1),axis=0)
def length(v,e):return np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
def get_e(k):
 d=base[k];f=d['f'];v=d['p'][-1];e=edges(f[-1] if f.ndim==3 else f);rest=length(v,e)
 z=v[e,2].mean(1);keep=(rest>3.)&(z>1100)
 return e[keep],rest[keep]
e={k:get_e(k)for k in arms}
def record(j):
 i=j//8;s.frame_set(i,subframe=(j%8)/8);dg=bpy.context.evaluated_depsgraph_get()
 r={'fr':j/8};a={};b={}
 for k in keys:
  v,f,_=read(objects[k],dg)
  if len(v)!=len(base[k]['p'][0]):raise ValueError((j,k,len(v)))
  a[k]=v,f
  if k not in ['0010','0009']:b[k]=tree(v,f)
  if j%8==0:r[k+'_offset']=round(float(np.linalg.norm(v-base[k]['p'][i],axis=1).max()),6)
  else:r[k+'_offset']=''
 for k in arms:
  v,f=a[k];l,rest=e[k];d=length(v,l)/rest
  for n,score in [('p95',np.percentile(d,95)),('p99',np.percentile(d,99)),('hi',(d>1.2).sum()),('mse',np.mean(np.square(np.log(d.clip(.001)))))]:
   r[k+'_'+n]=round(float(score),8)
 for k in affected:
  r[k+'_self']=selfhit(b[k],a[k][1])
  if k in silk:
   x,t=a[k];N=0;maxD=0
   for r0,r1 in b[k].overlap(b[k]):
    if r0>=r1 or set(t[r0])&set(t[r1]):continue
    gap=np.linalg.norm(x[t[r0],None,:]-x[t[r1]][None],axis=-1).min()
    N+=int(gap>.0002);maxD=max(gap,maxD)
   r[k+'_unconnected']=N;r[k+'_joint']=maxD
  for z in others+affected:
   if z==k or (z in affected and affected.index(z)<affected.index(k)):continue
   r[k+'_'+z]=len(b[k].overlap(b[z]))
 def patch(k):
  v,f=a[k];return v,f[base[k]['p'][-1,f,2].max(1)<965]
 x=patch('in');y=patch('out')
 r['vf']=round(points(x,y,tree(*x),tree(*y))[0],6)
 return r
out=R/(tag+'_'+str(step)+'_'+str(part)+'.csv')
with out.open('w',newline='')as fp:
 for h,j in enumerate(range(part*step,1369,step*parts)):
  r=record(j)
  if h==0:wr=csv.DictWriter(fp,fieldnames=list(r));wr.writeheader()
  wr.writerow(r)
  if h%30==0:fp.flush();print(j,h,round(time.perf_counter()-t0,1),flush=True)
print(tag,sha,round(time.perf_counter()-t0,2))