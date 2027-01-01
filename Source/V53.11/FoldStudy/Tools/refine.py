from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from foldbase import *
sc,oo,src=trialF('Y5')
fr=[]
for j in [*range(8*160,8*161+1),*[n*8 for n in [152,153,154,155,156,157,158,159,162,163,164]]]:
 sc.frame_set(j//8,subframe=j%8/8);dg=C.evaluated_depsgraph_get()
 p,t=geom(oo['Dress'],dg)
 a=oo['Dress'].evaluated_get(dg).modifiers[-1].node_group.nodes.get('Value').outputs[0].default_value
 from tension import s
 fr.append((p,t,s(a,.79,1.38),[tree(*geom(oo[n],dg))for n in ['0973','0972','0940']]))
p0=fr[0][0]
best=999
for rad in [18,27,40]:
 for dx,dy,dz in [(-1,0,0),(-1,.5,0),(-.6,1,0),(-.6,1,-.3),(0,1,0),(0,1,-.6),(0,0,-1)]:
  for amp in [.5,1,1.5,2,2.75,3.5,4.5]:
   if amp*np.linalg.norm([dx,dy,dz])>=best:continue
   df=np.exp(-(np.linalg.norm(p0-p0[981],axis=1)/rad)**2)[:,None]*np.array([dx,dy,dz])*amp
   for p,t,u,b in fr:
    v=p+df*u;q=tree(v,t)
    if len(hits(q,b[0]))or len(selfcheck(q,t))or len(hits(q,b[1]))or len(hits(q,b[2]))or v[:,2].min()<515.:break
   else:
    best=amp*np.linalg.norm([dx,dy,dz]);print('found',rad,amp,dx,dy,dz,flush=True)
    adj=np.load(cacheF/'pass5.npy');adj[:len(df)]+=df;np.save(cacheF/'pass6.npy',adj)
print('final',best)
