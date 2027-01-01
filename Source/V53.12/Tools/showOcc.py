"""Coverage on evaluated meshes in Blender. Measures body coverage, not material opacity."""
from pathlib import Path
import sys,math,json,numpy as np,time
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
T=R/'Temp';A=R/'Audit'
angles=np.array([(az,el)for el in (0,25,40,60,-20)for az in range(-180,180,15)])
az,el=np.radians(angles).T
dirs=np.c_[np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]
PC=len(k.v);SC=PC+len(k.q)
bfaces=k.T+PC;short=np.load(k.U/'shorts.npz')['f']+SC
trtime=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
visible=~np.isin(k.fl,['0972','0973','0940','0012'])
def tree(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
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
 folder=(R.parent/'V53.11/FoldStudy/Temp')if tag=='Y5'else T
 w=np.load(folder/(tag+'.npy'),mmap_mode='r')
 d=np.load(folder/(tag+'_coat.npz'));coat,cf=d['p'],d['f']
 ex=np.load(folder/(tag+'_extra.npz'));ep,ef=ex['p'],ex['f']
 def frame(i):
  p=np.vstack([w[i],coat[i],ep[i]])
  tri=trtime[i]if 0<i<171 else k.F
  if 0<i<171:assert np.all(k.lab[tri[:,0]]==k.fl)
  ct=cf[i][np.any(cf[i],axis=1)]+len(w[i])
  return p,np.vstack([tri[visible],ct,bfaces,short,ef[i]+len(w[i])+len(coat[i])]),ct
 p,ff,ct=frame(171)
 sh,bary=shoulder(p,ct)
 p0=frame(0)[0];x,y,z=p0[bfaces].mean(1).T
 wa=bfaces[(abs(x)<145)&(z>=1040)&(z<=1180)]
 hi=bfaces[(abs(x)<174)&(z>=855)&(z<=1000)]
 pools=[sh,wa,hi,short];sizes=list(map(len,pools));indices=np.cumsum([0]+sizes)
 print(tag,'pools',sizes,flush=True)
 assert len(sh)>500 and len(wa)>500 and len(hi)>500
 faces=np.vstack(pools);weights=np.vstack([bary,np.full((len(faces)-len(sh),3),1/3)])
 # All triangle centroids for shorts and two protected skin zones.
 out={'pools':sizes,'directions':angles.tolist(),'order':['shoulder','waist','pelvis','shorts'],'coverage':'geometric, opaque, front-facing samples; shorts area is visible projected mm² estimated from triangle centroids','rows':{}}
 useframe=[171,0,37,140,144,150,155,160,163]if 'test'in sys.argv else range(172)
 np.savez(T/('showTargets'+tag+'.npz'),faces=faces,bary=weights,v0=np.einsum('ijk,ij->ik',p0[faces],weights))
 reusable=[]
 if tag=='Z1' and (A/'showOccY5.json').exists() and (T/'showTargetsY5.npz').exists():
  prior=json.loads((A/'showOccY5.json').read_text())
  old=np.load(T/'showTargetsY5.npz')
  if prior['directions']==out['directions'] and np.array_equal(old['faces'],faces) and np.array_equal(old['bary'],weights):
   h=R.parent/'V53.11/FoldStudy/Temp'
   same=np.ones(len(w),bool)
   def mark(old,new):
    for i in np.flatnonzero(same):
     if not np.array_equal(old[i],new[i]):same[i]=False
   mark(np.load(h/'Y5.npy',mmap_mode='r'),w)
   for name,coord,tri in [('coat',coat,cf),('extra',ep,ef)]:
    with np.load(h/('Y5_'+name+'.npz')) as old:
     mark(old['p'],coord);mark(old['f'],tri)
   reusable=[int(i) for i in useframe if same[i]]
 out['identical_Y5_frames']=reusable
 print('identical to Y5 in all evaluated coordinates, triangles and sample indices',len(reusable),flush=True)
 for i in useframe:
  if i in reusable:
   out['rows'][str(i)]=prior['rows'][str(i)]
   out.setdefault('flags',[]).extend(r for r in prior.get('flags',[]) if r[0]==i)
   continue
  p,f,_=frame(i);b=tree(p,f)
  assert np.isfinite(p).all()
  pos=np.einsum('ijk,ij->ik',p[faces],weights)
  aa,bb,cc=p[faces].transpose(1,0,2);ns=np.cross(bb-aa,cc-aa)
  norms=k.unit(ns);area=k.lens(ns)*.5
  q=pos+norms*.025
  dots=dirs@norms.T
  vals=[];biggest=0
  pts=q.tolist();cut=indices[-2]
  for dr,cos in zip(dirs.tolist(),dots):
   front=np.flatnonzero(cos>1e-6)
   r=np.fromiter((j for j in front if b.ray_cast(pts[j],dr)[0] is None),dtype=int)
   ctr=np.searchsorted(r,indices)
   exposed=np.diff(ctr)
   vis=r[ctr[3]:]
   proj=float(np.sum(area[vis]*cos[vis]))if len(vis)else 0.
   vals.append(exposed.tolist()+[round(proj,3),int(len(front))])
   if sum(exposed[:3]):
    out.setdefault('flags',[]).append([int(i),angles[len(vals)-1].tolist(),r[:sum(exposed[:3])].tolist()])
   if sum(exposed[:3])>biggest:
    biggest=sum(exposed[:3]);sample=pos[r[:min(biggest,4)]].round(2).tolist()
  a=np.array(vals)
  if i%20==0 or biggest or i in [144,150,160,163,171]:
   print(i,'max',a.max(0).round(1).tolist(),'at',angles[a[:,4].argmax()],sample if biggest else None,round(time.monotonic()-start,1),flush=True)
  out['rows'][str(i)]=vals
  if i%20==0:(T/('showOcc'+tag+'.json')).write_text(json.dumps(out))
 dest=(A if 'test'not in sys.argv else T)/('showOcc'+tag+'.json')
 dest.write_text(json.dumps(out,separators=(',',':')))
for tag in sys.argv[sys.argv.index('--')+1:]:
 if tag in ('Y5','Z1'):run(tag)
