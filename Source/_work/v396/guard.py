"""Final unilateral layer constraint on compressed response and real, evaluated support.
If displacements create a new intersection with the leg, liner or seat, bound the local
garment response strength over a short C1 temporal ramp. Anatomical keys are immutable."""
from pathlib import Path
import numpy as np,sys,json,bpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
src,cache,to=sys.argv[sys.argv.index('--')+1:][:3]
a=np.load(p/(src+'.npz'));X=a['X'][1:];T=a['T'];n=len(T)
g=dict(np.load(p/(cache+'.npz')));R=a['R'][1:];N=a['N']
def sl(i):return slice(N[i],N[i+1])
def tr(x,f):return BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)
panel=[6,7,8,14];sk=[17,18,20,21]
tri=np.vstack([a['F%d'%k]+N[k]-N[6]for k in panel]).tolist()
skin=np.vstack([a['F%d'%k]+N[k]-N[17]for k in sk]).tolist()
end=N[15]-N[6];G=np.zeros((n,end,3),'f');DD={}
for k in panel:
 W=a['W%d'%k];I=a['I%d'%k]
 delta=g[f'coef{k}']@g[f'mode{k}'].reshape(len(g[f'mode{k}']),-1)
 delta=delta.reshape(n,len(W),3)*1000
 for t in range(n):
  M=np.einsum('nijk,ni->njk',R[t][I],W)
  G[t,N[k]-N[6]:N[k+1]-N[6]]=np.einsum('nij,nj->ni',M,delta[t])
# No special frame numbers. Seat bounds are obtained from the evaluated collision object.
bpy.ops.wm.open_mainfile(filepath=str(p/(src+'.blend')),load_ui=False,use_scripts=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
s.frame_set(int(T[len(T)//2]));seat=next(o for o in s.objects if o.name.startswith('38 · 座垫'))
e=seat.evaluated_get(bpy.context.evaluated_depsgraph_get());u=np.array([e.matrix_world@v.co for v in e.data.vertices])*1000
z=tr(u,[list(z.vertices)for z in e.data.loop_triangles])
def hit(x,tree,d,t):
 q=x[N[6]:N[15]]+d*t;v=tr(q,tri)
 return len(v.overlap(tree))+(len(v.overlap(z))if q[:,2].min()<u[:,2].max()+.05 else 0)
weight=np.ones(n);note=[]
for sweep in range(3):
 changed=0
 for i,x in enumerate(X):
  if weight[i]<=.0001 or (sweep and prior[i]==weight[i]):continue
  body=tr(x[N[17]:N[22]],skin);cnt=hit(x,body,G[i],weight[i])
  if cnt:
   wt=weight[i]
   for r in (.83,.68,.48,.28,.12,0.):
    if not hit(x,body,G[i],wt*r):break
   note.append([int(T[i]),cnt,round(wt*r,3)]);weight[i]=wt*r;changed+=1
 prior=weight.copy()
 for i in np.where(prior<1.)[0]:
  u0=np.clip(np.abs(np.arange(n)-i)/4,0.,1.)
  weight=np.minimum(weight,prior[i]+(1-prior[i])*(u0*u0*(3.-2.*u0)))
 print('pass',sweep,changed,flush=True)
 if not changed:break
for k in panel:g['coef%d'%k]*=weight[:,None]
g['attenuation']=weight
np.savez(p/(to+'.npz'),**g)
(p/(to+'.json')).write_text(json.dumps(dict(profile=weight.tolist(),tests=note),indent=1),'utf8')
print('contact bound',len(note),np.percentile(weight,[0,5,25,50,95]),flush=True)

