from pathlib import Path
import numpy as np,json
T=Path('Temp')
paths=[[90,91,93,95,159,164,168,171],[353,354,356,359,247,246],[89,92,97,163,166,172,176],[350,288,286,254,252,251]]
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/norm(a)[...,None]
def angle(a,b):return np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1))).item()
r={'scope':'F171 evaluated 0937 triangles, geometric dihedral. Original common 23 edges selected across front rolled panel. Topology retained.','paths':paths}
for name in ['GeomA1','GeomB1','FrameD']:
 data=np.load(T/f'ridge{name}.npz')
 p,f=data['p'],data['f']
 P=p[f];n=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
 edges={}
 for q,face in enumerate(f):
  for a,b in zip(face,np.roll(face,1)):edges.setdefault(tuple(sorted([a,b])),[]).append(q)
 out=[]
 for i,path in enumerate(paths):
  for a,b in zip(path,path[1:]):
   u,v=edges[tuple(sorted([a,b]))];out.append(dict(crease=i,i=a,j=b,deg=angle(n[u],n[v]),length=norm(p[a]-p[b]).item()))
 r[name]={'angles':out,'med':np.median([x['deg']for x in out]).item(),'inner':np.median([x['deg']for x in out if x['crease']<2]).item(),'outer':np.median([x['deg']for x in out if x['crease']>1]).item()}
 print(name,{k:round(v,2)for k,v in r[name].items()if k!='angles'},'count',len(out))
g=np.load(T/'clothFormal_0937.npz');c=np.load(T/'clothUV_H0937.npz');u=c['uv'][g['idx']]*c['res']/c['ppm']
p=np.load(T/'ridgeAnimD.npy')[:,g['li'][g['idx']]];q=norm(u-np.roll(u,1,1))/norm(p-np.roll(p,1,2))
r['uv_over_length']=[q.min().item(),q.max().item()];print(r['uv_over_length'])
(T/'ridgeProfile.json').write_text(json.dumps(r,indent=1),'utf8')
