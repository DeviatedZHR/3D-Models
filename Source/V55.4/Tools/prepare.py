"""24 fps transfer using the project's BVH evaluator, no hand-drawn paths."""
from pathlib import Path
import sys,json
base=Path(__file__).resolve().parents[1];motion=base.parent/'V49/Motion'
sys.path.insert(0,str(motion))
from bvh385 import Bvh,R,Slerp,np,unit,smooth
from scipy.ndimage import gaussian_filter1d as gauss
src=motion/'sources/bandai'
N=175; i=np.arange(N);D={};sources={}
def screen(x):return np.stack([x[:,0],-x[:,2],x[:,1]],-1)
def get(key,part):
 b=Bvh(next(src.glob(part)));p,m=b.fk()
 sources[key]=dict(filename=b.path.name,sha=b.sha,frames=b.count,dt=b.dt)
 if key=='wave':
  x=np.clip((i-6)*1.17 + 2.5*(1-smooth((i-2)/14))-2.1*(smooth((i-3)/14)-smooth((i-19)/15)),0,83)
  w=smooth((x-43)/7)[:,None]
  def sample(v):
   def at(t):return np.stack([np.interp(t,np.arange(b.count),j) for j in v.T],-1)
   return gauss((1-w)*at(x)+w*at(x+117),.90,axis=0,mode='nearest')
  D['source_wave']=x;D['source_blend']=w[:,0]
 else:
  x=np.clip((i-72)*1.32,0,b.count-1)
  def sample(v):return gauss(np.stack([np.interp(x,np.arange(b.count),j) for j in v.T],-1),1.,axis=0,mode='nearest')
  D['source_bow']=x
 def pos(n):return p[:,b.idx[n]]
 for n,k,v in [('body','Neck','Hips'),('head','Head','Neck'),('clav','UpperArm_R','Shoulder_R'),('up','LowerArm_R','UpperArm_R'),('low','Hand_R','LowerArm_R'),('shoulders','UpperArm_L','UpperArm_R'),('idle','LowerArm_L','UpperArm_L')]:
  D[key+'_'+n]=unit(screen(sample(pos(k)-pos(v))))
 for k,j,sg in [('finger',0,-1),('palm',1,1)]:
  D[key+'_'+k]=unit(screen(sample(sg*m[:,b.idx['Hand_R'],:,j])))
get('wave','*wave-both*');get('bow','*bow_normal*')
D['wave']=smooth((i-1)/12.)*smooth((84-i)/16.)
D['bow']=smooth((i-75)/16.)*smooth((174-i)/17.)
(base/'Audit'/'sources.json').write_text(json.dumps(dict(start=180,end=354,sources=sources,wave='right arm 0-50 x 160-200, overlap 43-50 onto 160-167',bow='spine, head and shoulder line; restrained angle and timing'),indent=2),'utf8')
np.savez_compressed(base/'Tools/source.npz',**D)
print(sources)
