"""Measure actual Blender dependency graph output, including projected L/R, cap and inner anchors."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sew50 import *
def compare(s,role,clip,ranges,name,dest):
 start=time.monotonic();parts=[937,938,939,940,943,946,947,974,975]
 objs={k:part(s,role,k)for k in parts}
 lookup=read(root/'Rig/cloth50.json')
 gl=read(root/'Model/Web/garments50.json')
 pair=gl[0]['seamPairs']
 def loc(ix):
  for k,(a,b) in lookup['ranges'].items():
   if a<=ix<b:return int(k),lookup['mapping'][k][ix-a]
  raise KeyError(ix)
 pairs={}
 for j,t in pair:
  k,ix=loc(j);q,h=loc(t);pairs.setdefault((k,q),[]).append([ix,h])
 for i,g in enumerate(gl):
  for j,t in enumerate(g['anchors']):
   if t<0:continue
   q,h=loc(t);pairs.setdefault((974+i,q),[]).append([j,h])
 pairs={k:np.array(v).T for k,v in pairs.items()}
 rec={'role':role,'clip':clip,'reopened':dest is not None,'model':digest(models/(role+'.blend')),'pairs':{str(k):t.shape[1] for k,t in pairs.items()},'clips':{}}
 chunks={};count=0;events=[]
 p={k:np.empty((len(o.data.vertices),3),'f') for k,o in objs.items()}
 for track,seq in ranges.items():
  stats=[];first={}
  for f in seq:
   s.frame_set(int(f));dg=bpy.context.evaluated_depsgraph_get()
   for k,t in p.items():
    o=objs[k].evaluated_get(dg)
    assert len(o.data.vertices)==len(t) and np.max(np.abs(np.asarray(o.matrix_world)-np.eye(4)))<1e-5
    o.data.vertices.foreach_get('co',t.ravel())
    assert np.isfinite(t).all()
    if f in [719,749,781,1206,2180,2223,3059,3403,3605]:chunks[f'{f}_{k}']=t.copy()
    if k in (974,975) and k not in first:first[k]=t.copy()
   gaps=[np.linalg.norm(p[k][i]-p[h][j],axis=1).max()*1000 for (k,h),(i,j) in pairs.items()]
   if max(gaps)>1:events.append([int(f),max(gaps)])
   stats.append(gaps);count+=1
   if count%250==0:print('CHECK',role,count,round(time.monotonic()-start,1),len(events),flush=True)
  rec['clips'][track]=dict(frames=len(seq),max_mm=np.max(stats,axis=0).tolist(),travel_mm={str(k):float(np.max(np.linalg.norm(p[k]-t,axis=1))*1000)for k,t in first.items()})
 rec.update(frames=count,above_1mm=events,seconds=time.monotonic()-start)
 rec['max_mm']=max(max(t['max_mm']) for t in rec['clips'].values())
 rec['pass_seams']=not events
 out=root/'Validation/V50'
 write(out/(name+'.json'),rec);np.savez_compressed(out/(name+'.npz'),**chunks)
 print('RESULT',role,count,rec['max_mm'],len(events),flush=True)
if __name__=='__main__':
 role,name=args()
 f=temp/(name+'.blend');s=load(f)
 compare(s,role,'samples',{'legacy':[719,749,781,1206]},name,f)

