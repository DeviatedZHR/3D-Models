import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parents[1];Q=W.parent/'V52.16'
sys.path[:0]=[str(Q/'Tools'),str(W/'Tools')]
from core16 import *
from sleeve12 import spin,mesh,points
import hits16
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='C3');ob=ids(sc);activate(sc,171)
import flank53 as mod
from opening16 import sections
ref={tuple(k.split('_')):np.asarray(v,dtype=int).T for k,v in json.loads((D.parent/'V52.13/Mapping/seams13.json').read_bytes())['seams'].items()}
keep={'skin','skinInner','skinCoat','skinL','skinR','skinHook','hookArm','hookRibbon','armL','armR','coatSelf','armcoatL','armcoatR','clipL','clipR','seal','seal2','seal3','seal4','stitchL','stitchR','panelL','panelR','coat','seamClip','badge','badgeSleeve','stitchSelf','metalSleeve','sleeveDressL','sleeveDressR','trimL'}
hits16.parts={k:v for k,v in hits16.parts.items()if k in keep}
names=set('/'.join(hits16.parts.values()).split('/'))
names.update(['0937','0974'])
print(mod.apply(sc,ob,float(args[0])),flush=True)
wrong={};largest=0
loops=range(172) if 'full'in args else [171,1,2,3,4,6,9,13,25,37,61,66,70,73,76,85,93,103,108,120,130,140,150]
for fr in loops:
 activate(sc,fr)
 v=[];g={};i=0;xyz={}
 for n in names:
  m=mesh(ob[n]);p=points(m);xyz[n]=p;v.append(p)
  m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
  g[n]=(slice(i,i+len(p)),ix,ix.tolist());i+=len(p)
 for (a,b),(x,y)in ref.items():largest=max(largest,float(np.linalg.norm(xyz[a][x]-xyz[b][y],axis=1).max()))
 for name,num in hits16.sample(np.concatenate(v),g).items():
  if num:wrong.setdefault(name,[]).append([fr,num])
 if fr==171:
  for part in ('0938','0939','0940'):
   p=xyz[part];t=g[part][1];tr=hits16.BVHTree.FromPolygons((p*.001).tolist(),t.tolist(),all_triangles=True)
   for a,b in tr.overlap(tr):
    if a>=b or len(set(t[a])&set(t[b])):continue
    ix=t[a];iy=t[b]
    if np.min(np.linalg.norm(p[ix,None]-p[None,iy],axis=-1))<.002:continue
    print(part,ix,iy,'at',p[ix].round(1).tolist(),p[iy].round(1).tolist())
  np.savez(W/'Temp'/('flank_'+args[1]+'.npz'),**xyz)
  t=np.concatenate([xyz[n][g[n][1]] for n in ['0938','0939','0940','0972','Dress','0937','0943']])
  t=t[(t[:,:,2].max(1)>=1140)&(t[:,:,2].min(1)<=1265)&(abs(t[:,:,0]).min(1)<295)]
  for sg,n in [(-1,'0939'),(1,'0938')]:
   top=None;gaps=[]
   for z in range(1140,1266):
    r=sections(t,z,sg)
    gap=max((c-b for (_,b),(c,_) in zip(r,r[1:]) if 75<b<165 and c<185),default=0.)
    if gap>=3:gaps.append(z)
   print(n,gaps[:1],gaps[-1:],len(gaps),flush=True)
print('Seam',largest,'Collisions',[(n,len(a),a[:8])for n,a in wrong.items()],flush=True)

