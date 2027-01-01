from pathlib import Path
import sys,math,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from test import *
exec('sides='+S.split('sides=')[1].split('def inspect(key)')[0]);C=bpy.context
from mathutils.bvhtree import BVHTree
def selfcheck(g):
 if len(g)==0:return 0
 a,inv=np.unique(g.reshape(-1,3),axis=0,return_inverse=True)
 ff=inv.reshape(-1,3)
 t=BVHTree.FromPolygons(a.tolist(),ff.tolist(),all_triangles=True)
 h=np.array(t.overlap(t),dtype=int).reshape(-1,2);h=h[h[:,0]<h[:,1]]
 return int((~(ff[h[:,0],:,None]==ff[h[:,1],None,:]).any((1,2))).sum())
def stat(p):
 return np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
js={}
for lv in [0,1,2,3]:
 load()
 sc=setup('AR2')
 m0=test.meshdata(sc)
 if lv:c.apply(sc,lv)
 m1=test.meshdata(sc)
 r={}
 for n in ['0972','Dress','0937','0940','0943','Metal']:
  a,fa=m0[n];b,fb=m1[n];a=a*[1e3,-1e3,1e3];b=b*[1e3,-1e3,1e3]
  if not len(fa):continue
  g0=a[fa];g1=b[fa]
  ch=(abs(g0-g1)>1e-4).any((1,2));g0=g0[ch];g1=g1[ch]
  g2=b[fb]
  h=g2.mean(1)
  gp=g2[(abs(h[:,0])<100)&(h[:,2]>1230)&(h[:,2]<1390)&(h[:,1]>20)]
  nf=0
  v=dict(selfcheck=selfcheck(gp)if n!='Metal' else None)
  if len(g0):
   a0,a1=stat(g0),stat(g1);norm=lambda x:np.linalg.norm(x,axis=1)
   ca=np.sum(a0*a1,axis=1)/(norm(a0)*norm(a1))
   ma=norm(a1)/norm(a0);v.update(maxangle=float(np.arccos(np.clip(ca.min(),-1,1))*180/np.pi),area=np.percentile(ma,[0,5,50,95,100]).tolist(),nf=int((ca<0.).sum()),count=len(g0))
  r[n]=v
 tris,ids,parts=gather(sc)
 tip=float(cut(tris['crown'],0,0)[:,:,2].max()-.2)
 pt=np.array([0.,min(depths(cut(tris['crown'],0,0),2,tip)),tip])
 near=nearest(tris,parts,tip,pt)
 for k in ['sash','silk','metal','seat','lapel','coat']:
  near[k]={'inner':metric(triangles(tris[k]),triangles(tris['inner']))}
 print(lv,'stats',r,flush=True)
 print(lv,'near',[(k,round(v["inner"]["mm"],3),round(v.get("min_mm",9999),3))for k,v in near.items()],flush=True)
 js[lv]=[r,near]
 (here/'shape.json').write_text(json.dumps(js,ensure_ascii=False,indent=1),'utf-8')

