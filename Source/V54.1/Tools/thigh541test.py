from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,coords,hits,tree,selfcheck
from studio535 import shot,engine
import thigh541
R=ROOT541;T=R/'Temp'
s,o=load541('B1',out);b16.activate(s,171)
ob=o['0972']
def dump(tag):
 b16.activate(s,171);dg=C.evaluated_depsgraph_get()
 p,f=geom(ob,dg);m=ob.evaluated_get(dg).data
 n=np.array([x.vector[:]for x in m.corner_normals])
 i=np.array([x.vertex_index for x in m.loops])
 print('n',np.percentile(n,[0,100]),'obj',tag,p.shape,f.shape,flush=True)
 np.savez(T/f'thigh541{tag}.npz',p=p,f=f,n=n,i=i)
def picture(tag):
 engine();s.render.image_settings.file_format='WEBP';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;s.render.engine='CYCLES';s.cycles.max_bounces=2
 for a,h,name in [(0,-12,'front'),(-60,-10,'side')]:
  shot(s,T/f'thigh541{tag}{name}.webp',171,a,(-92,-50,762),228,(830,670),8,h)
dump('before')
if 'pic'in sys.argv:picture('before')
thigh541.apply(s,o);dump('after')
if 'pic'in sys.argv:picture('after')
result=[]
for f in (range(172)if 'all'in sys.argv else [171,37,130,150,160,165,157.5]):
 s.frame_set(int(f),subframe=f-int(f));dg=C.evaluated_depsgraph_get()
 p,t=geom(ob,dg);b=tree(p,t)
 row={'frame':f}
 for k in ['0973','0940','Dress']:
  v,w=geom(o[k],dg);row[k]=len(hits(b,tree(v,w)))
 row['self']=len(selfcheck(b,t));result.append(row)
 if f%20==0 or f==171:print(row,flush=True)
(T/('thigh541all.json' if 'all'in sys.argv else 'thigh541test.json')).write_text(json.dumps(result))
