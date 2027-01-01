from red import *
import math
from mathutils.bvhtree import BVHTree
exec('def triangles('+q.read_text(encoding='utf8').split('def triangles(')[1].split('def nearest(')[0])
subsets=['body','inner','coat','lapel','seat','metal','sash','silk','ring','pin','base','beam','stud','padL','padR','crown']
p={k:t[(t[:,:,0].max(1)>-145)&(t[:,:,0].min(1)<145)&(t[:,:,2].max(1)>1200)&(t[:,:,2].min(1)<1410)&(t[:,:,1].max(1)>0)] for k,t in ps.items() if k in subsets}
tip=np.array([0.,min(depths(cen['crown'],2,1363.24289)),1363.24289])
zz=np.arange(1246.,1359.8,.5)
add=np.maximum(0.,np.array([sample(z)['add_dress'] for z in zz]))
zz=np.r_[1215,zz,1360]
add=np.r_[0,add,0.]
def slide(t,amt,width):
 t=t.copy();x,d,z=t.transpose(2,0,1);m=np.abs(x)/width; dx=np.exp(-m*m);dz=np.interp(z,zz,add)
 d+=(d>15)*amt*dx*dz
 return t
def full(title,amp,w):
 a={k:(slide(t,amp*(.80 if k=='body' else 1.),w) if k in ['inner','body'] else t)for k,t in p.items()}
 tree={k:triangles(t)for k,t in a.items()}
 def pair(i,j):
  o=metric(tree[i],tree[j])
  return dict(mm=o['mm'],overlap=o['overlap_pairs'],**({}if o['overlap_pairs']else dict(witness=o["source"],target=o["target"])))
 q={i:pair(i,'inner') for i in ['coat','lapel','seat','ring','base','beam','stud','padL','padR','metal','sash','silk','crown','body']}
 for i,j in [('metal','sash'),('metal','silk'),('metal','lapel'),('metal','coat'),('seat','sash'),('seat','silk'),('seat','coat'),('seat','lapel'),('body','coat'),('body','lapel')]:
  q[i+'_'+j]=pair(i,j)
 hit=tree['inner'][1].find_nearest(tip);q['tip']=dict(mm=hit[-1],overlap=0,witness=tip.tolist(),target=list(hit[0]))
 print(title, {k:(round(v['mm'],2) if not v['overlap'] else -v['overlap'])for k,v in q.items()}, flush=True)
 dog={k:cut(t,0,0)for k,t in a.items()}
 for zz in [1350.,1330.,1323.,1314.,1300.,1290.,1280.]:
  print('applied',zz,round(max(depths(dog['inner'],2,zz))-max(depths(cen['inner'],2,zz)),2),round(max(depths(dog['inner'],2,zz))-sample(zz)['target'],2))
 return q
js={}
for title,amp,w in [('base',0,55),('red55',1,55),('red35',1,35),('red75',1,75),('relaxed',.75,55)]:
 js[title]=full(title,amp,w)
 (folder/'experiment.json').write_text(json.dumps(js,indent=1))

