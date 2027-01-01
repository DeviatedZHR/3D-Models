"""Evaluate the actual, staged packet snapshots; no solver flags, no playback state."""
from pathlib import Path
import argparse, csv, hashlib, os, json, sys
import numpy as np
from scipy.spatial.transform import Rotation
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]/'V50'
os.environ['NUMBA_CACHE_DIR']=str(D/'jit')
sys.path.insert(0,str(R/'Lining'))
import test_lining as test
L=test.L
t=L['faces']
def norm(z):return np.linalg.norm(z,axis=-1)
def dot(x,y):return np.sum(x*y,axis=-1)
def normals(y,t=t):
 a,b,c=y[t].transpose(1,0,2);return np.cross(b-a,c-a)
def divide(x,y):return x/np.maximum(1.e-18,y)
def degrees(a,b):return np.degrees(np.arccos(np.clip(divide(dot(a,b),norm(a)*norm(b)),-1,1)))
def adjacent():
 edges={}
 for i,row in enumerate(t):
  for j,k in zip(row,np.roll(row,1)):
   e=tuple(sorted([j,k]));edges.setdefault(e,[]).append(i)
 return np.asarray([pair for pair in edges.values() if len(pair)==2])
adj=adjacent();pairs=np.flatnonzero(L['anchors']>=0)
idx_rest=norm(normals(L['pos'].astype(float)))*1e6
def mass(p,t):return norm(normals(p,t))*.5
def matrices(name,frame):
 i=frame-(701 if name=='legacy'else 1)
 A=np.fromfile(R/f'Motion/Clips/{name}.bin','<f4',count=156*7,offset=i*156*7*4).reshape(156,7)
 return Rotation.from_quat(A[:,:4]).as_matrix()
def triangle_stats(frame,reference,anim,mode,clip,index):
 q=frame[:len(L['pos'])]
 baseline=normals(reference)
 n=normals(q);ratio=norm(n)/idx_rest
 folds=degrees(n[adj[:,0]],n[adj[:,1]])
 k=3208 if clip=='guide'else 1402 if clip=='happy' else int(np.argmin(ratio))
 near=np.any(adj==k,axis=1)
 A,a=test.evaluate(frame,anim)
 u=degrees(n,baseline)
 s=dict(clip=clip,index=index,stage=mode,tri=k,area_frac=ratio[k],min_area_frac=ratio.min(),min_tri=int(np.argmin(ratio)),below_10pct=int((ratio<.1).sum()),focus_vs_skin_deg=u[k],focus_dihedral_max_deg=folds[near].max(),dihedral_max_deg=folds.max(),normal_vs_skin_over90=int((u>90).sum()),normal_vs_trunk_over90=int(a[0]),join_max_mm=a[-2],waist_min_z_mm=a[-1])
 for label,y in [('self',[0]),('body',[1,2,3,4]),('trunk',[1]),('arms',[2]),('hands',[3]),('legs',[4]),('shorts',[5]),('dress',[6]),('collar',[7]),('coat',[8])]:
  row=A[y].sum(axis=0)
  s[label+'_pairs']=int(row[0]);s[label+'_mm']=row[1]
  if label=='dress':s[label+'_shared']=int(row[4])
 return s
def assemble(key,obj):
 fitted=obj[key]
 return np.ascontiguousarray(np.vstack([obj[key+str(i)]if i>=972 else fitted[test.src.sel(i)]for i in test.D]),'d')*1e3
def mapping():
 fmap={tuple(sorted(x)):i for i,x in enumerate(test.D[972]['faces'])}
 return {str(k):dict(vertices=t[k].tolist(),body_triangles=[fmap[tuple(sorted(i))]for i in L['body_index'][t[k]]],body_indices=L['body_index'][t[k]].tolist(),body_weights=L['body_weight'][t[k]].tolist(),one_ring_triangles=np.where(np.isin(t,t[k]).any(axis=1))[0].tolist(),anchors=L['anchors'][t[k]].tolist())for k in (3208,1402)}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('folder',nargs='?',default='Frames')
 a.add_argument('--tag',default='audit')
 args=a.parse_args()
 out=[];hashes={};stat=[]
 for p in sorted((D.parent/args.folder).glob('*-[0-9][0-9][0-9].npz')):
  clip,f=p.stem.split('-')
  f=int(f)
  with np.load(p)as data:
   for run in ('old',''):
    reference=np.asarray(data[run+'raw975'],'d')*1e3
    V=matrices(clip,f)
    for key in ('raw','pose','final'):
     mode=run+key
     frame=assemble(mode,data)
     out.append(triangle_stats(frame,reference,V,mode,clip,f))
     if key!='raw':
      y=frame[:len(L['pos'])]
      z=y-reference
      for id in [3208,1402]:
       ids=t[id];edges=np.array([ids,np.roll(ids,-1)]).T
       gradient=norm(z[edges[:,0]]-z[edges[:,1]])
       n=normals(y); na=normals(reference)
       di=degrees(n[adj[:,0]],n[adj[:,1]])
       related=np.any(adj==id,axis=1)
       shift=norm(y[ids]-np.asarray(data['old'+key+'975'][ids],'d')*1000)
       stat.append(dict(clip=clip,index=f,stage=mode,tri=id,peak_delta_gradient_mm=gradient.max(),peak_shift_vs_old_mm=shift.max(),area_frac=norm(n)[id]/idx_rest[id],normal_turn_deg=degrees(n[id],na[id]),peak_dihedral_deg=di[related].max()))
   hashes[p.name]=digest(p)
 if not out:raise ValueError('No inputs')
 for tag,values in [(args.tag,out),(args.tag+'-gradient',stat)]:
  with (D/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
 (D/(args.tag+'-inputs.json')).write_text(json.dumps(dict(frames=hashes,source_maps=mapping(),local_model_hashes={p:digest(D/p) for p in ('support.npz','fix.py','patch.npz')},script=digest(Path(__file__)),triangle_kernel=digest(R/'Lining/triangle.py'),audit_kernel=digest(R/'Lining/test_lining.py')),indent=2),'utf8')
 print(len(out),'rows')
 for rec in out:
  if rec['stage']=='final':print(rec['clip'],rec['index'],'area',round(rec['area_frac'],4),'n90',rec['normal_vs_skin_over90'],'seam',round(rec['join_max_mm'],5),'self/body/dress',rec['self_pairs'],rec['body_pairs'],rec['dress_pairs'])

