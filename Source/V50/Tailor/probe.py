from skin import *
from scipy.spatial import cKDTree
import itertools
K=[937,938,939,940,943]
split=np.load('Rig/Blender/split.npz')
def border(f):
 e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);a,c=np.unique(e,axis=0,return_counts=True)
 return a[c==1]
if __name__=='__main__':
 for k in [*K,946,947]:
  p=xyz[sel(k)]*1000
  f=tris(k);e=border(f)
  print(k,len(p),len(f),len(e),len(np.unique(p.round(3),axis=0)), np.round([p.min(0),p.max(0)]).ravel(),len(np.unique(split[key(k)])) if key(k) in split else None)
 for i,j in itertools.combinations(K,2):
  p=xyz[sel(i)]*1000;q=xyz[sel(j)]*1000;d,m=cKDTree(q).query(p)
  x=np.where(d<1.6)[0];print(i,j,len(x),'mm',np.round(np.percentile(d[x],[0,50,100]),4) if len(x) else round(d.min(),3),'diff',sum(((w[sel(i)][x]!=w[sel(j)][m[x]])|(ids[sel(i)][x]!=ids[sel(j)][m[x]])).any(1)))
 for name in ['Web/legacy-overlay','Web/interactive-overlay','SolverOutput/legacy-overlay','SolverOutput/both-pose','SolverOutput/both-collision']:
  buf=gzip.decompress(Path('Cache/'+name+'.gz').read_bytes());a,b,l=json.loads(buf[4:4+int.from_bytes(buf[:4],'little')]);print(name,a,b,[[k,len(r),min(r),max(r),n] for _,k,r,n in l if int(k[-4:]) in K])
 print('joints', [(i,b['name']) for i,b in enumerate(rig[:42])]);print([k for k in meta['fitNames'] if int(k[5:9]) in K][:20])
