"""Coverage on evaluated meshes in Blender. Measures body coverage, not material opacity."""
from pathlib import Path
import sys,math,json,numpy as np,time
try:
 from mathutils.bvhtree import BVHTree
 FAST=False
except ImportError:
 import open3d as ray
 FAST=True
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
T=R/'Temp';A=R/'Audit'
angles=np.array([(az,el)for el in (0,25,40,60,-20,-35,-50)for az in range(-180,180,15)])
az,el=np.radians(angles).T
dirs=np.c_[np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]
PC=len(k.v);SC=PC+len(k.q)
bfaces=k.T+PC;short=np.load(k.U/'shorts.npz')['f']+SC
trtime=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
visible=~np.isin(k.fl,['0972','0973','0940','0012'])
def tree(p,f):
 if not FAST:return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 scene=ray.t.geometry.RaycastingScene(nthreads=4)
 scene.add_triangles(ray.core.Tensor.from_numpy(np.ascontiguousarray(p,'f')),ray.core.Tensor.from_numpy(np.ascontiguousarray(f,'uint32')))
 return scene
def batch(scene,pts,dots):
 j,h=np.nonzero(dots>1e-6)
 rays=np.empty((len(h),6),'f');rays[:,:3]=pts[h];rays[:,3:]=dirs[j]
 covered=scene.test_occlusions(ray.core.Tensor.from_numpy(rays),nthreads=4).numpy()
 out=np.zeros_like(dots,bool);out[j,h]=~covered
 return out
def shoulder(p,cf):
 b=tree(p,bfaces);co=tree(p,k.F[k.fl=='0937'])
 sh=tree(p,np.vstack([k.F[np.isin(k.fl,['0938','0939','0943'])],cf]))
 a=[];ix=[];no=[]
 for side in [-1,1]:
  for x in range(80,156):
   for y in range(-75,76):
    pt,n,i,_=b.ray_cast((side*x,y,1600.),(0.,0.,-1.))
    if pt is None or pt.z<=1315.:continue
    if n.z<0:n=-n
    l0=co.ray_cast(pt,(0.,0.,1.))[3]
    l1=co.ray_cast(pt,n)[3]
    if l0 is None or l1 is None:continue
    if sh.ray_cast(pt,(0.,0.,1.),l0-.001)[3] is not None:continue
    if sh.ray_cast(pt,n,l1-.001)[3] is not None:continue
    a.append(list(pt));ix.append(i);no.append(list(n))
 f=bfaces[ix];aa,bb,cc=p[f].transpose(1,0,2)
 mat=np.stack([aa-cc,bb-cc,np.array(no)],axis=2)
 uv=(np.linalg.inv(mat)@(np.asarray(a)-cc)[:,:,None])[:,:2,0]
 return f,np.c_[uv,1.-uv.sum(1)]
def run(tag):
 start=time.monotonic()
 folder=(R.parent/'V53.12/Temp')if tag=='Z1'else T
 w=np.load(folder/(tag+'.npy'),mmap_mode='r')
 d=np.load(folder/(tag+'_coat.npz'));coat,cf=d['p'],d['f']
 ex=np.load(folder/(tag+'_extra.npz'));ep,ef=ex['p'],ex['f']
 def frame(i):
  p=np.vstack([w[i],coat[i],ep[i]])
  tri=trtime[i]if 0<i<171 else k.F
  if 0<i<171:assert np.all(k.lab[tri[:,0]]==k.fl)
  ct=cf[i][np.any(cf[i],axis=1)]+len(w[i])
  return p,np.vstack([tri[visible],ct,bfaces,short,ef[i]+len(w[i])+len(coat[i])]),ct


 p,_,ct=frame(171)
 base=R.parent/'V53.12'
 old=np.load(base/'Temp/showTargetsZ1.npz')
 prior=json.loads((base/'Audit/showOccZ1.json').read_text())
 p0=frame(0)[0]
 x,y,z=p0[bfaces].mean(1).T
 collar=np.array(prior['pools'],int)
 lo=bfaces[(abs(x)<145)&(z>=1000)&(z<1040)] if tag=='Z1' else np.load(T/'showTargetsZ1.npz')['faces'][len(old['faces']):]
 faces=np.vstack([old['faces'],lo]);weights=np.vstack([old['bary'],np.full((len(lo),3),1/3)])
 assert np.min(faces)>=PC and np.max(faces)<len(w[0])
 sizes=prior['pools']+[len(lo)]
 inds=np.cumsum([0]+sizes);m=inds[4]
 same=tag=='Z1'
 assert prior['directions']==angles[:120].tolist()
 if same:
  assert np.allclose(old['v0'],np.einsum('ijk,ij->ik',p0[faces[:m]],weights[:m]),rtol=0,atol=.0005)
  ws,wc=len(ep[0]),0
  bs,bc=0,0
 else:
  ws,wc=int(ex['waist_start']),int(ex['waist_count'])
  assert ws+wc==ep.shape[1] and wc>0
  if 'binding_start'in ex.files:
   bs,bc=int(ex['binding_start']),int(ex['binding_count'])
  else:
   with np.load(base/'Temp/Z1_extra.npz')as h:bs=h['p'].shape[1]
   bc=ws-bs
  if bc>0:
   assert bs+bc==ws and np.all(np.any(((ef>=bs)&(ef<bs+bc)).all(-1),axis=1))
  assert np.all(np.any((ef>=ws).all(-1),axis=1)) and np.max(ef)<ws+wc
 if 'cross'not in sys.argv and 'test'not in sys.argv:np.savez(T/('showTargets'+tag+'.npz'),faces=faces,bary=weights,v0=np.einsum('ijk,ij->ik',p0[faces],weights))
 print(tag,'pools',sizes,'waist mesh',ws,wc,'views',len(angles),flush=True)
 out={'pools':sizes,'directions':angles.tolist(),'order':['shoulder','waist','pelvis','shorts','lowerWaist'],
 'coverage':'Opaque geometry. For each view count visible front-facing shoulder, waist, hip and safety shorts samples; estimate projected shorts area (mm2); number of all front-facing samples; visible lower waist. Lower waist rest z 1000-1040 mm, waist 1040-1180 mm. Identical target indices in both versions.',
 'engine':'Open3D CPU raycasting' if FAST else 'Blender BVHTree','binding_start':bs,'binding_count':bc,'waist_start':ws,'waist_count':wc,'reused_prior_Z1_directions':120 if same and not FAST else 0,'rows':{},'flags':[]}
 useframe=[171,0,13,37,130,140,144,150,155,158,159,160,161,163,164,166,168]if 'test'in sys.argv else list(range(172))
 for i in useframe:
  p,f,_=frame(i);b=tree(p,f)
  assert np.isfinite(p).all()
  pos=np.einsum('ijk,ij->ik',p[faces],weights)
  aa,bb,cc=p[faces].transpose(1,0,2);ns=np.cross(bb-aa,cc-aa)
  norms=k.unit(ns);area=k.lens(ns)*.5
  pts=pos+norms*.025;dots=dirs@norms.T
  if FAST:free=batch(b,pts,dots)
  else:pts=pts.tolist()
  vals=[]
  prev={tuple(j):v for k0,j,v in prior.get('flags',[])if k0==i}if same else {}
  for j,(dr,cos) in enumerate(zip(dirs.tolist(),dots)):
   if same and j<120 and not FAST:
    front=m+np.flatnonzero(cos[m:]>1e-6)
    r=[int(h)for h in front if b.ray_cast(pts[h],dr)[0]is None]
    oldrow=prior['rows'][str(i)][j]
    vals.append(oldrow[:5]+[int(oldrow[5]+len(front)),len(r)])
    ids=prev.get(tuple(angles[j]),[])+r
   else:
    front=np.flatnonzero(cos>1e-6)
    r=np.flatnonzero(free[j]) if FAST else np.fromiter((h for h in front if b.ray_cast(pts[h],dr)[0]is None),dtype=int)
    ctr=np.searchsorted(r,inds);counts=np.diff(ctr)
    vis=r[ctr[3]:ctr[4]];proj=float(np.sum(area[vis]*cos[vis]))if len(vis)else 0.
    vals.append(counts[:4].tolist()+[round(proj,3),len(front),int(counts[4])])
    ids=r[:ctr[3]].tolist()+r[ctr[4]:].tolist()
   if ids:out['flags'].append([i,angles[j].tolist(),ids])
  a=np.array(vals)
  if i%20==0 or 137<=i<=170 or i==171:
   print(i,'max',a.max(0).round(1).tolist(),'waist (-20,-35,-50)',a[-72:,1].reshape(3,24).max(1).tolist(),round(time.monotonic()-start,1),flush=True)
  out['rows'][str(i)]=vals
  if i%40==0 and 'cross'not in sys.argv and 'test'not in sys.argv:(T/('showOcc'+tag+'.json')).write_text(json.dumps(out))
 dest=T/('showCross'+tag+'.json') if 'cross'in sys.argv else (T/('showTest'+tag+'.json')if 'test'in sys.argv else A/('showOcc'+tag+'.json'))
 dest.write_text(json.dumps(out,separators=(',',':')))
for tag in (sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else sys.argv[1:]):
 if tag in ('Z1','A1'):run(tag)
