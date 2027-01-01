from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from mathutils import Vector
D=Path(__file__).resolve().parent
summary={}
for k in 'DX':
 d=dict(np.load(D/f'{k}pose.npz'));p,f,bi,mm,ids,w=[d[j]for j in ('p','f','bi','mm','ids','w')];n=d['n'].tolist()
 out=summary[k]={}
 cl=np.unique(f[(mm>=10)&(mm<=13)])
 body=np.unique(f[mm==9])
 cn=(np.abs(p[:,0])<78)&(p[:,1]<-25)&(p[:,2]>1210)&(p[:,2]<1335)
 side=(p[:,0]<-72)&(p[:,0]>-134)&(p[:,2]>1280)&(p[:,2]<1390)
 for typ,(part,sel) in {'centralcloth':(cl,cn),'centralbody':(body,cn),'rightCloth':(cl,side),'rightBody':(body,side)}.items():
  ii=part[sel[part]]
  if not len(ii):continue
  a=[]
  a.append(len(ii))
  for pose in ('U','U50'):
   dv=d[pose][ii]-d['R'][ii]
   a.append([np.median(dv[:,2]).round(2),np.median(np.linalg.norm(dv,axis=1)).round(2),np.percentile(np.linalg.norm(dv,axis=1),95).round(2)])
  print(k,typ,a)
  out[typ]=a
 for id in ([85] if k=='D' else [85,83]):
  which=59 if id==85 else 33
  inds=np.where(bi==id)[0];assert (w[inds].max(1)==1.).all()
  arm_ids=[which,which+1,which+2,which+3]
  sf=f[(mm>=10)&(mm<=13)&(np.isin(bi[f],arm_ids).sum(axis=1)>=2)]
  print(k,n[id],len(sf))
  sample=[]
  for s in ('R','U','U50'):
   v=d[s];q=d[s+'q'];r=d[s+'r']
   tree=BVHTree.FromPolygons(v.tolist(),sf.tolist(),all_triangles=True)
   distances=[]
   for ii in inds:
    a,b,c,h=tree.find_nearest(v[ii])
    distances.append(h)
   if s=='R':
    chosen=inds[np.argsort(distances)[:30]];pairs=[]
    for ii in chosen:
     a,b,c,h=tree.find_nearest(v[ii])
     pairs.append((ii,sf[c],a))
   anchor=[]
   for ii,t,pt in pairs:
    now=barycentric_transform(pt,*[Vector(x)for x in d['R'][t]],*[Vector(x)for x in v[t]])
    anchor.append(np.linalg.norm(np.array(now)-v[ii]))
   probe=[s,len(inds),v[inds].mean(0).round(2).tolist(),np.percentile(distances,[0,5,50]).round(2).tolist(),np.percentile(anchor,[25,50,75]).round(2).tolist(),np.round(np.max(abs(r[id]-r[which])),8)]
   sample.append(probe);print(k,probe)
  out[n[id]]=sample
(D/'audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf-8')

