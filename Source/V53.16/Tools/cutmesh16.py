"""V53.16 close fit review. Mesh source, measurement and interactive slice export.
Run using python -B Tools/cutmesh16.py C1 D1 D X. Inputs are evaluated vertices in mm.
"""
import os,sys,hashlib,base64,json,time,csv
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['NUMBA_NUM_THREADS']='1'
import numpy as np
R=Path(__file__).resolve().parents[1]
T=R/'Temp';U=R/'Audit'
A=R.parent/'V53.15'
F=R.parent/'V53.10'
sys.path.insert(0,str(R.parent/'V53.13/Tools'))
from section13 import k,sf,sets
def geo(p,t):
 a=np.asarray(t,dtype=np.int32)
 ids=np.unique(a)
 assert ids.min()>=0 and ids.max()<p.shape[1]
 if len(ids)==p.shape[1]:return p,a
 if np.array_equal(ids,np.arange(ids[0],ids[-1]+1)):
  return p[:,ids[0]:ids[-1]+1],a-ids[0]
 return p[:,ids],np.searchsorted(ids,a).astype('i')
def frame(t,f):
 if t.ndim==2:return t
 q=t[f]
 return q[(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2])]
def data(tag):
 if tag in ('D','X'):
  o=np.load(F/'Temp'/f'pose{tag}.npz')
  p=o['v'];t=o['f'];kind=o['part'];c=sets(p[0],t)
  masks={'D':{'Dinner':(c==88)&(kind==10),'Dcoat':(c==1)&np.isin(kind,[10,11])},
         'X':{'X':c==16,'Xcoat':np.isin(c,[51,489])&(kind==10)}}
  return {name:geo(p,t[sel[t].all(1)])for name,sel in masks[tag].items()}
 temp=A/'Temp'if tag=='C1'else T
 p=np.load(temp/f'{tag}.npy',mmap_mode='r')
 assert p.shape==(172,len(k.v)+len(k.q)+2088,3)
 m={'body':(p[:,len(k.v):len(k.v)+len(k.q)],k.T),'short':(p[:,len(k.v)+len(k.q):],sf)}
 tr=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
 for group,labs in [('lapel',['0937','0943']),('sleeve',['0938','0939']),('side',['Cascade'])]:
  mask=np.isin(k.fl,labs)
  faces=np.array(tr[:,mask],dtype='i')
  faces[0]=k.F[mask]
  faces=np.concatenate([faces,k.F[mask][None]])
  m[group]=geo(p,faces)
 d=np.load(temp/f'{tag}_dress.npz')
 m['dress']=geo(d['p'],d['f'])
 c=np.load(temp/f'{tag}_coat.npz')
 m['coat']=geo(c['p'],c['f'])
 extras=np.load(temp/f'{tag}_extra.npz')
 q=extras['p'];t=extras['f']
 wi=int(extras['waist_start']);bc=int(extras['binding_count'])
 assert wi+int(extras['waist_count'])==q.shape[1]
 ei=wi-bc
 for name,lo,hi in [('lining',wi,q.shape[1]),('facing',0,ei),('edge',ei,wi)]:
  if hi==lo:continue
  f=frame(t,0)
  sub=f[(f.min(1)>=lo)&(f.max(1)<hi)]-lo
  assert len(sub)>0
  assert all(np.array_equal(frame(t,j),f)for j in [37,130,160,171])
  m[name]=(q[:,lo:hi],sub)
 return m
centers=np.load(F/'Temp/poseX.npz')['joints'][:,[10,19]].mean(1)
frames=[0,13,25,37,85,118,130,140,*range(144,172)]
def stat_points(p):
 x,y,z=p.T;x=abs(x)
 return {'shell':(z>=1165)&(z<1400),'collar':(z>=1400)&(z<1440),'front':(x<97)&(y<-73)&(z>1150)&(z<1320),
         'central':(x<9)&(y<-73)&(z>1190)&(z<1320),
         'main':(x>=9)&(x<97)&(y<-73)&(z>1150)&(z<1320),
         'side':(x>=85)&(x<135)&(y>=-73)&(y<5)&(z>1130)&(z<1295),
         'belly':(x<83)&(y<-35)&(z>1070)&(z<1150),
         'back':(x<100)&(y>5)&(z>1130)&(z<1345),
         'neck':(x<68)&(y<-20)&(z>=1320)&(z<1420)}
def tridata(p,t):
 a,b,c=p[t].astype('d').transpose(1,0,2)
 n=np.cross(b-a,c-a)
 area=np.linalg.norm(n,axis=1)
 return (a+b+c)/3,n/np.maximum(area[:,None],1e-12),area*.5
def qtl(x,w):
 ix=np.argsort(x);w=w[ix];cs=w.cumsum()
 return x[ix[np.searchsorted(cs,cs[-1]*np.array([.5,.9,.95]))]]
def weight_summary(mask,d,angle,area):
 pick=mask&(area>1e-4)
 if not pick.any():return None
 g=area[pick];h=d[pick];a=angle[pick]
 q=qtl(h,g);n=qtl(a,g)
 return [int(pick.sum()),*np.round([q[0],q[1],q[2],h.max(),n[0],n[1],n[2],g[h<=1.].sum()/g.sum()*100,g.sum()/100],4).tolist()]
def nearest(target,tri,points,normals=None):
 import open3d as o3
 scene=o3.t.geometry.RaycastingScene(nthreads=1)
 typ=o3.core.Dtype
 arr=lambda a:o3.core.Tensor(np.ascontiguousarray(a,'f'),dtype=typ.Float32)
 scene.add_triangles(arr(target),o3.core.Tensor(np.ascontiguousarray(tri,'uint32'),dtype=typ.UInt32))
 res=scene.compute_closest_points(arr(points),nthreads=1)
 dst=np.linalg.norm(res['points'].numpy()-points,axis=1)
 assert np.isfinite(dst).all()
 if normals is None:return dst
 n=res['primitive_normals'].numpy()
 ang=np.degrees(np.arccos(np.clip(abs(np.einsum('ij,ij->i',n,normals)),0,1)))
 assert np.isfinite(ang).all()
 return dst,ang
def rim_samples(mesh,seq):
 p,t=mesh['dress'];body,bf=mesh['body'];f=frame(t,171)
 e,counts=np.unique(np.sort(np.vstack([f[:,[i,(i+1)%3]] for i in range(3)]),axis=1),axis=0,return_counts=True)
 boundary=e[(counts==1)&(p[171,e,2].min(1)>1200)]
 collar=p[171,boundary,2].min(1)>1419
 arm=~collar
 assert collar.any() and arm.any()
 # Each edge contributes four equally spaced quadrature points plus its endpoints for extrema.
 n=4;w=(np.arange(n)+.5)/n
 pos=p[171,boundary]
 zones={'neck':collar,'armLo':arm&(pos[:,:,0].mean(1)<0),'armHi':arm&(pos[:,:,0].mean(1)>=0)}
 report={}
 for j in seq:
  s=p[j,boundary];weight=np.linalg.norm(s[:,0]-s[:,1],axis=1)
  v=np.concatenate([s,s[:,:1,:]*(1-w[None,:,None])+s[:,1:,:]*w[None,:,None]],1)
  d=nearest(body[j],frame(bf,j),v.reshape(-1,3)).reshape(-1,n+2)
  result={}
  for key,z in zones.items():
   L=weight[z]
   near=d[z,2:].ravel();l=np.repeat(L/n,n)
   q=qtl(near,l)
   result[key]=[int(z.sum()),*np.round([L.sum(),d[z].min(),q[0],q[1],d[z].max(),l[near<.3].sum()/l.sum()*100],4).tolist()]
  report[str(j)]=result
 return report
def distances(mesh,seq):
 result={}
 for l,a,b in [('inner','dress','body'),('outer','coat','dress')]:
  V,S=mesh[a];U,F=mesh[b]
  for f in seq:
   v=V[f];t=frame(S,f)
   ref=U[f];rf=frame(F,f)
   pt,n,area=tridata(v,t)
   masks=stat_points(V[171,t].mean(1))
   pick=np.logical_or.reduce(list(masks.values()))
   pt=pt[pick];n=n[pick];area=area[pick]
   dist,angles=nearest(ref,rf,pt,n)
   r={j:weight_summary(sel[pick],dist,angles,area)for j,sel in masks.items()}
   if f==171:
    vr=v[stat_points(v)['front']]
    d=nearest(ref,rf,vr)
    r['frontVert']=[int(len(vr)),*np.percentile(d,[0,50,90,100]).round(4).tolist()]
   result.setdefault(str(f),{})[l]=r
 return result
def stretch(mesh,n,seq):
 g={}
 for label in n:
  v,t=mesh[label];t=frame(t,171)
  mask=stat_points(v[171,t].mean(1))['front']
  t=t[mask]
  s=np.roll(t,-1,axis=1)
  area=tridata(v[171],t)[2]
  base=np.linalg.norm(v[171,t]-v[171,s],axis=2)
  valid=(base>1)&(area[:,None]>.0001)
  e=np.sort(np.stack([t[valid],s[valid]],1),axis=1)
  e=np.unique(e,axis=0)
  assert len(e)>0,label
  l=np.linalg.norm(v[171,e[:,0]]-v[171,e[:,1]],axis=1)
  g[label]={}
  for f in seq:
   ratio=np.linalg.norm(v[f,e[:,0]]-v[f,e[:,1]],axis=1)/l
   ex=(np.linalg.norm(v[f,t]-v[f,s],axis=2)>base*1.2)&valid
   g[label][str(f)]=[len(e),*np.round([np.percentile(ratio,95),ratio.max(),100*area[ex.any(1)].sum()/area.sum()],5).tolist()]
 return g
def bake(tag,mesh,seq,quick=False):
 tm=time.monotonic()
 ns=['Dinner','Dcoat']if tag=='D'else ['X','Xcoat']if tag=='X'else ['dress','coat']
 out={'tag':tag,'frames':seq,'extent':'mm, F171 original indices. X from V53.10 PMX bilateral hip centre. Surface distance uses triangle centre, weighted by actual triangle area, excluding faces <= 0.0001 mm². Raw geometric normal angle is unoriented.', 'columns':['count','median','p90','p95','max','normal50','normal90','normal95','within1_percent','area_cm2'],'frontVert':['count','min','median','p90','max'],'strain_columns':['n_edges','ratio95','peak','area_over20_pct']}
 out['strain']=stretch(mesh,ns,seq)
 if tag in ['C1','D1']:
  out['dist']=distances(mesh,seq)
  out['rim']=rim_samples(mesh,seq)
  out['rim_columns']=['edge_count','length_mm','min_mm','median_mm','p90_mm','max_mm','within_0.3_pct']
  print(tag, json.dumps(out['dist']['171'],ensure_ascii=False)[:1300],flush=True)
 path=T/f'cuts16test{tag}.json'if quick else U/f'cuts16{tag}.json'
 path.write_text(json.dumps(out,allow_nan=False,ensure_ascii=False,separators=(',',':')),'utf8')
 print(tag,'measured',len(seq),round(time.monotonic()-tm,2),'sec',flush=True)
 if quick or tag in ['X','D']:return
 with (U/f'cuts16{tag}.csv').open('w',encoding='utf-8-sig',newline='')as stream:
  w=csv.writer(stream);w.writerow(['版本','帧','层间','区域','面数','面心间距中位_mm','P90_mm','P95_mm','最远面心_mm','几何法线夹角中位_deg','P90_deg','P95_deg','1mm内面积_%','样区面积_cm²'])
  for f,values in out['dist'].items():
   for l,q in values.items():
    for name,row in q.items():
     if name=='frontVert' or not row:continue
     w.writerow([tag,f,{'inner':'白搭至人体','outer':'外衣至白搭'}[l],{'shell':'衣身','collar':'立领','central':'前中跨接','main':'前片两侧','front':'前片','side':'侧腰至腋下','back':'上背','neck':'颈前与上缘','belly':'腹前'}[name],*row])
def export(tag,m):
 cache={}
 def record(a,fmt='<u2'):
  b=np.ascontiguousarray(a,dtype=fmt).tobytes()
  h=hashlib.sha256(b).hexdigest()[:20]
  cache[h]=base64.b64encode(b).decode()
  return h
 out={}
 for label,(P,t) in m.items():
  sel=t if t.ndim==2 else frame(t,171)
  p0=P[171,sel]-centers[171]
  # Use whole triangles. Do not truncate crossing segments at boundaries.
  # Drop only isolated components outside the study volume at every sampled instant.
  if label in ['X','body','Dinner','Dcoat'] and t.ndim==2:
   keep=np.zeros(len(sel),bool)
   for f in frames:
    b=P[f]-centers[f]
    yes=(b[:,2]>-270)&(b[:,2]<540)&(abs(b[:,0])<350)&(b[:,1]>-490)&(b[:,1]<360)
    keep|=yes[sel].any(1)
   P,t=geo(P,t[keep])
  assert P.shape[1]<65535
  out[label]=[]
  for f in frames:
   p=P[f].astype(float)-centers[f].astype(float)
   # Per-frame, per-axis quantization. Every coordinate error stays below 0.015 mm.
   lower=p.min(0)
   step=np.maximum(1e-6,(p.max(0)-lower)/65535.)
   v=np.rint((p-lower)/step).astype('<u2')
   assert np.abs(lower+step*v-p).max()<.015
   tri=frame(t,f)
   assert tri.min()>=0 and tri.max()<len(v)
   values=[record(v),record(tri),lower.round(8).tolist(),step.round(13).tolist()]
   if label in ('body','dress'):
    # Supplemental byte stores the signed rounding residual. Thin D1 cloth edges
    # require finer coordinates than the main layer stack.
    r=np.clip(np.rint(((p-lower)/step-v)*256),-128,127).astype('i1')
    assert np.abs(lower+step*(v+r.astype(float)/256)-p).max()<.0001
    values.append(record(r,'i1'))
   out[label].append(values)
 meta={'layers':out,'origins':centers[frames].astype(float).round(5).tolist(),'frames':frames,'pool':cache}
 dest=T/f'cuts16{tag}.json'
 dest.write_text(json.dumps(meta,allow_nan=False,separators=(',',':')),'utf8')
 print('geometry',tag,dest.stat().st_size,'bytes',flush=True)
def test():
 for k1 in sys.argv[1:]:
  if k1 not in ['C1','D1','D','X']:continue
  m=data(k1)
  quick='quick'in sys.argv
  if not 'nodist'in sys.argv:bake(k1,m,[37,130,160,171]if quick else list(range(172)),quick)
  if 'mesh' in sys.argv:export(k1,m)
if __name__=='__main__':test()
