"""Inspect the current package directly. Coordinates for sections and wire inspection exported in metres."""
import numpy as np,sys,json,hashlib
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'V45/Engine'));sys.path.insert(0,str(P.parents[1]/'_work/shared'))
from skin import *
L=lambda x:np.linalg.norm(x,axis=-1)
norm=lambda x:x/np.maximum(L(x)[...,None],1e-15)
def topology(x,f,n=None,tol=1.e-6):
 x=np.asarray(x,float);f=np.asarray(f,dtype=int)
 v,inv=np.unique(np.round(x/tol),axis=0,return_inverse=True);m=inv.reshape(-1)[f]
 def stats(t):
  edges=np.column_stack((t.ravel(),np.roll(t,1,axis=1).ravel()))
  _,index,ct=np.unique(np.sort(edges,1),axis=0,return_inverse=True,return_counts=True)
  signed=np.bincount(index.ravel(),weights=np.sign(edges[:,0]-edges[:,1]))
  return dict(edges=len(ct),boundary=int((ct==1).sum()),nonmanifold=int((ct>2).sum()),inconsistent_pair=int(((ct==2)&(signed!=0)).sum()))
 edges=np.column_stack((m.ravel(),np.roll(m,1,axis=1).ravel()))
 graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v)))
 ncomp,lab=connected_components(graph,directed=False)
 tri=x[f];a=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 raw=stats(f);weld=stats(m)
 out=dict(vertices=len(x),faces=len(f),welded_vertices=len(v),raw=raw,welded=weld,components=ncomp,
          euler=len(v)-weld['edges']+len(f),area_mm2=(L(a)*.5e6).sum(),area_below_1e_6mm2=int((L(a)<2e-12).sum()),
          min_area_mm2=L(a).min()*.5e6,volume_L=float((a*tri[:,0]).sum()/6*1000))
 if n is not None:
  out.update(normal_reversed=int(((n[f].mean(1)*a).sum(1)<0).sum()),invalid_normals=int((abs(L(n)-1)>.03).sum()))
 return out
def make_normals(x,f):
 a,b,c=x[f].transpose(1,0,2)
 normal=np.cross(b-a,c-a);pt=np.zeros_like(x)
 for j in range(3):np.add.at(pt,f[:,j],normal)
 return norm(pt)
def section(v,f,o,a):
 p=v[f];q=(p-o)@a;u=(q>=0)!=(np.roll(q,1,1)>=0)
 if not u.any():return np.empty((0,2,3))
 x=p[u];y=np.roll(p,1,1)[u]
 return (x+(y-x)*(-q[u]/((y-x)@a))[:,None]).reshape(-1,2,3)
def audit():
 D=np.load(P/'candidate.npz');p=D['pos'].astype(float);f=D['faces'];b=D['ids'];u=D['weights'].astype(float)
 nn=make_normals(p,f);region=D['region']
 detail=dict(support_sha256=hashlib.sha256((P/'candidate.npz').read_bytes()).hexdigest(),support=topology(p,f,nn),glb={},master={},game={},samples={})
 e=np.unique(np.sort(np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel())),1),axis=0)
 detail['support'].update(max_weight_error=float(abs(u.sum(1)-1).max()),welded_wire_edges=len(e),bounds_mm=(1000*np.stack([p.min(0),p.max(0)])).round(3).tolist())
 keys=[559,844,848,849,850,938,939,940,946]
 meshes={0:(p,f)}
 for k in keys:
  s=sel(k);v=xyz[s];t=tris(k)
  n=V[s,20:23].view('i1')/127
  detail['glb'][str(k)]=topology(v,t,n)
  meshes[k]=v,t
 for edition in ('master','game'):
  data=np.load(P/(edition+'_bind.npz'))
  for k in map(str,keys):detail[edition][k]=topology(data['v'+k],data['f'+k],data['n'+k])
 try:
  import pm
  detail['pmx']=dict(sha256=hashlib.sha256(pm.data).hexdigest(),layers=[])
  for i in range(2):
   ix=np.unique(pm.F[pm.Mat==i]);mask=np.full(len(pm.P),-1);mask[ix]=np.arange(len(ix))
   layer=topology(pm.P[ix],mask[pm.F[pm.Mat==i]],pm.N[ix],1.e-4)
   detail['pmx']['layers'].append(dict(name=pm.mats[i][0],vertices=layer['vertices'],faces=layer['faces'],components=layer['components'],welded=layer['welded']))
 except (ImportError,FileNotFoundError):
  detail['pmx']='Original PMX audit requires the project source and _work/shared/pm.py'
 samples=dict(pos=p.astype('f'),normal=nn.astype('f'),edges=e.astype('i'),region=region)
 planes=[('z'+str(h),np.array([0,0,h/1000]),np.array([0,0,1.]))for h in [785,810,850,890,940,950,990,1030,1070,1110,1130,1150,1190,1210,1250,1290,1320]]
 for k0,k1,tag in [(37,41,'L'),(64,68,'R')]:
  d=norm(bind[k1]-bind[k0])
  planes.extend([('arm'+tag+str(t),bind[k0]+d*t*.001,d)for t in [0,30,60,125,200,245,290,355,375,395]])
 sections={}
 for name,o,a in planes:
  sections[name]=dict(point=o.tolist(),normal=a.tolist(),parts={})
  for k,(v,t)in meshes.items():
   seg=section(v,t,o,a)
   if not len(seg):continue
   samples[name+'_'+str(k)]=seg.astype('f')
   sections[name]['parts'][str(k)]=dict(segments=len(seg),bounds_mm=(1000*np.stack((seg.min((0,1)),seg.max((0,1))))).round(3).tolist())
 (P/'temp_sections.json').write_text(json.dumps(sections,indent=1),'utf8')
 np.savez_compressed(P/'temp_wire.npz',**samples)
 print(detail['support'],flush=True)
 q=p[f];rest_n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);rest_area=L(rest_n)
 sample_data=dict(faces=f,rest=p)
 for c in json.loads((root/'Motion/clips.json').read_bytes()):
  tag=c['id'];R,H=matrices(read(tag));count=len(H)
  select=np.unique(np.rint(np.linspace(0,count-1,7)).astype(int))
  results=[];poses=[]
  for a in range(0,count,10):
   r=R[a:a+10];h=H[a:a+10];v=0.;orientation=0.
   for j in range(4):
    idx=b[:,j]
    v=v+u[None,:,j,None]*(np.einsum('fnab,nb->fna',r[:,idx],p-bind[idx])+h[:,idx])
    orientation=orientation+u[None,:,j,None]*np.einsum('fnab,nb->fna',r[:,idx],nn)
   assert np.isfinite(v).all()
   tri=v[:,f];n=np.cross(tri[:,:,1]-tri[:,:,0],tri[:,:,2]-tri[:,:,0]);area=L(n)
   volume=(n*tri[:,:,0]).sum((1,2))/6*1000
   ratio=area/rest_area
   anti=((n*orientation[:,f].mean(2)).sum(2)<0)
   results.extend(np.column_stack([volume,ratio.min(1),ratio.max(1),anti.sum(1),(ratio<.1).sum(1),(ratio<.01).sum(1)]))
   poses.extend([v[t-a]for t in select if a<=t<a+len(v)])
  M=np.array(results);sample_data[tag]=np.array(poses,dtype='f')
  detail['samples'][tag]=dict(frame_count=count,selected_frames=select.tolist(),vol_min_max_L=[float(M[:,0].min()),float(M[:,0].max())],
      min_relative_face_area=float(M[:,1].min()),max_relative_face_area=float(M[:,2].max()),normal_warning_frames=int((M[:,3]>0).sum()),
      normal_warning_max=int(M[:,3].max()),area_below_10pct_frames=int((M[:,4]>0).sum()),area_below_1pct_frames=int((M[:,5]>0).sum()),
      per_frame=M.round(6).tolist())
  print(tag,M.min(0),M.max(0),flush=True)
 np.savez_compressed(P/'candidate_pose.npz',**sample_data)
 (P/'temp_audit.json').write_text(json.dumps(detail,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':audit()
