"""V53.11 discrete mesh intersection audit on the shoulder facing."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5311 import *
def audit(sc,oo,frames):
 hist=[];clearance=[]
 targets=['0972','0937','0938','0939','0940','0943','Dress']
 for fr in frames:
  activate(sc,fr);dg=C.evaluated_depsgraph_get()
  p,t=geom(oo['Facing'],dg);tr=tree(p,t)
  assert (len(p),len(t))==(429,623)
  d=[]
  for n in targets:
   a,b=geom(oo[n],dg);q=tree(a,b)
   if n=='0972':dist=np.percentile([q.find_nearest(point)[3]for point in p],[0,50,100])
   d.append(len(hits(tr,q)))
  d.append(len(selfcheck(tr,t)))
  print(fr,d,dist.round(3),len(p),flush=True)
  hist.append(d);clearance.append(dist.round(4).tolist())
 print('counts',np.array(hist).sum(0),flush=True)
 return dict(frames=list(frames),targets=targets+['Facing self'],intersections=hist,totals=np.array(hist).sum(0).tolist(),vertexToBodyGapMinMedianMax_mm=clearance,vertices=len(p),triangles=len(t))
if __name__=='__main__':
 sc,oo,src=get5311('Y3','source' in sys.argv)
 out=audit(sc,oo,range(172))
 A11.mkdir(exist_ok=True)
 (A11/'shoulderTest.json').write_text(json.dumps(out),encoding='utf8')

