"""Read actual packed rest and motion assets. Re-evaluate seams, strain and motion separately
from the solver. The optional V49 branch only reads baseline resources."""
import os,sys,csv
from pathlib import Path
R=Path(__file__).resolve().parents[1]
tag=sys.argv[1] if len(sys.argv)>1 else 'V50'
A=R if tag=='V50' else R.parent/'V49'
assert tag in ('V49','V50')
sys.path.insert(0,str(A/'Physics'))
from engine.skin import *
from engine import legacy_input
from scipy.spatial import cKDTree
dest=R/'Validation/V50';dest.mkdir(exist_ok=True)
seams=json.loads((R/'Rig/seams50.json').read_bytes());parts=(937,938,939,940,943)
d=np.full(len(xyz),-1)
for nm,(a,n) in meta['objs'].items():d[a:a+n]=int(nm[-4:])
xmap={};gauges={}
for k in parts[:-1]:
 s=sel(k);tab=[t for t in seams['rows'] if t['piece']==k]
 xmap[k]=np.array([(t['local'][0],t['strip'][0])for t in tab]).T
 assert np.array_equal(xyz[s][xmap[k][0]],xyz[sel(943)][xmap[k][1]])
 if k in [938,939]:
  f=tris(k)
  E=np.unique(np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],axis=1),axis=0)
  p=xyz[s];ds=np.load(R/'Rig/ease50.npz')[str(k)+'_mm']
  E=E[(ds[E].min(1)<=112)]
  L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
  gauges[k]=(E,L)
def layer(x,pack):
 for row,t in pack.items():
  for ix,v in t:
   if d[ix[0]] in x:
    k=d[ix[0]];x[k][row,ix-sel(k).start]+=v*.00001
def legacyfit(R,B,x,blocks):
 for k in parts:
  ii=np.arange(sel(k).start,sel(k).stop)
  fit=np.zeros_like(x[k])
  for idx,vec,unit,a in blocks:
   z=d[idx]==k
   if z.any():fit[:,idx[z]-ii[0]]+=vec[None,z]*(a[:,None,None].astype(float)*unit)
  for u in range(4):
   j=ids[ii,u];x[k]+=w[ii,u][None,:,None]*np.einsum('fnab,fnb->fna',R[:,j],fit)
def gap(x,l,step,project):
 for k,(i,h) in xmap.items():
  if project and tag=='V50':
   # Garments.stitch enforces duplicates including UV/normal splits; shader uses the same PALETTE.
   for pair in seams['rows']:
    if pair['piece']==k:
     x[k][:,pair['local']]=x[943][:,[pair['strip'][0]]]
  g=np.linalg.norm(x[k][:,i]-x[943][:,h],axis=2)*1000
  l[str(k)+'_'+step]=g.max(1)
  if k==938:l['938_median_'+step]=np.median(g,1)
def summary(out,rows):
 for k,(E,L)in gauges.items():
  P=out[k]
  st=np.linalg.norm(P[:,E[:,0]]-P[:,E[:,1]],axis=2)/L
  for name,data in [('max_ratio',st.max(1)),('p95_ratio',np.percentile(st,95,axis=1)),('min_ratio',st.min(1)),('max_delta_mm',(st*L-L).max(1)*1000),('edge_jump_mm',np.max(abs(np.diff(st,axis=0,prepend=st[:1]))*L,axis=1)*1000)]:
   rows[str(k)+'_'+name]=data
def calc(clip):
 anim=np.fromfile(A/'Motion/Clips'/f'{clip}.bin','<f4').reshape(-1,156,7)
 n=len(anim)
 ro,b=matrices(anim);x={k:skin(ro,b,k)for k in parts}
 l={};gap(x,l,'raw',False)
 if clip=='legacy':
  blocks,contact=legacy_input.read(anim)
  legacyfit(ro,b,x,blocks);gap(x,l,'pose',True)
  layer(x,contact);gap(x,l,'contact',True)
  layer(x,legacy_input.decode(A/'Cache/Web/legacy-overlay.gz',d,n)[0])
 else:
  for step,label in [('pose','pose'),('collision','contact')]:
   layer(x,legacy_input.decode(A/'Cache/SolverOutput'/f'{clip}-{step}.gz',d,n)[0])
   gap(x,l,label,False)
 gap(x,l,'final',True);summary(x,l)
 return l
catalog=json.loads((A/'Motion/catalog.json').read_bytes())
out=[];report={}
for item in catalog['clips']:
 k=item['id'];l=calc(k)
 labels=[i for a,b in item['timeline']for i in range(a,b+1)]
 assert len(labels)==item['frames']
 for i,f in enumerate(labels):
  out.append(dict(clip=k,index=i+1,frame=f,**{key:float(z[i])for key,z in l.items()}))
 report[k]={name:float(z.max()) for name,z in l.items()}
 report[k]['above_alarm']=int(np.sum(np.max([l[str(j)+'_final']for j in parts[:-1]],axis=0)>1))
 print(k,report[k]['above_alarm'],flush=True)
assert len(out)==2611
with (dest/(tag+'-seams.csv')).open('w',encoding='utf-8-sig',newline='')as fp:
 wtr=csv.DictWriter(fp,fieldnames=list(out[0]));wtr.writeheader();wtr.writerows(out)
(dest/(tag+'-seams.json')).write_text(json.dumps(report,indent=1),'utf8')

