from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
import legs533 as leg
import hits532 as hit
d=dict(np.load(U/'R1.npz'));labels=d['ids'][d['part']]
fil=np.load(U/'filmR1.npy',mmap_mode='r');tri=np.load(U/'trisR1.npy',mmap_mode='r')
p0=d['v'][0];foregoing={n:np.flatnonzero(labels==n) for n in ['0972','0973','Dress','0940','0959','0960','0965','0966','0961','0963','Cascade']}
print(leg.apply(sc,ob),flush=True)
hit.parts={f'{a}_{b}':a+'/'+b for a,b in [('0972','0972'),('0972','0973'),('0972','Dress'),('0972','0940'),('0972','Cascade'),('0972','0959'),('0972','0960'),('0959','0959'),('0960','0960'),('0965','0959'),('0966','0960'),('0959','0961'),('0960','0963'),('0959','0960')]}
def getsum(v,g):
 return {k:t for k,t in hit.sample(v,g).items() if t}
out={};changed={}
for i in list(range(141,172))+list(range(141)):
 activate(sc,i);dep=C.evaluated_depsgraph_get()
 base=fil[i] if i<171 else np.load(U/'naturalR1.npz')['v'][0]
 val=base.copy();f=tri[i].copy() if i<171 else d['f'].copy()
 temp=[]
 for n in ['0972','0959','0960','0965','0966']:
  obj=ob[n].evaluated_get(dep);m=obj.data;idx=foregoing[n]
  mat=np.asarray(obj.matrix_world)
  v=morph10.coords(m.vertices)@mat[:3,:3].T+mat[:3,3]*1000
  val[idx]=v
  m.calc_loop_triangles();ts=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ts.ravel())
  mask=(f[:,0]>=idx.min())&(f[:,0]<=idx.max())
  f[mask]=ts+idx.min()
  active=(p0[idx,2]>121)&(p0[idx,2]<771.)
  if (~active).any():assert abs(v[~active]-base[idx[~active]]).max()<.01,(n,i)
  temp.append(float(np.linalg.norm(v-base[idx],axis=1).max()))
 if i in (0,1,37,130,140,150,160,171):np.save(root/f'Temp/legpose{i}.npy',val)
 old=getsum(base,hit.faces(d,tri[i] if i<171 else d['f']));new=getsum(val,hit.faces(d,f))
 out[i]=[old,new,temp]
 if i%25==0 or i in (140,150,160,171):print(i,old,new,temp,flush=True)
 if old!=new:changed[i]=[old,new]
print('changes',len(changed),list(changed.items())[:3],flush=True)
(root/'Temp/legverify.json').write_text(json.dumps(out),'utf8')
