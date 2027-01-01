from pathlib import Path
import sys,numpy as np,bpy,json,hashlib
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
from base541 import b16,load541,C,out
from mathutils import Vector
p0=next((T/'rev6').glob('*.blend'));h=hashlib.sha256(out.read_bytes()).hexdigest()
assert h.startswith('970a598f')
a=np.array([[129,133,138,142,146,151,219,220,223,227,229,236],
 [132,137,141,145,149,833,218,222,225,226,234,365],
 [139,143,147,150,158,834,221,224,230,228,363,366]])
R0={'scope':'Saved evaluated geometry. Nearest unsigned distance to body 0972 triangles, mm. 12 fixed points in each of three rows spanning both lapel halves. F171 neutral, F037 raised arms, F130 arms crossed. Same retargeted animation, not game-native. Distances on previous B1 from rev6, revised B1 and A1 read from current file.','hash':h,'rows':a.tolist(),'data':{}}
G={}
for tag,file in [('previous',p0),('current',out),('A1',out)]:
 s,o=load541('B1' if tag!='A1' else tag,file);d={'hash':hashlib.sha256(file.read_bytes()).hexdigest()}
 for t in (171,37,130):
  s.frame_set(t);dg=C.evaluated_depsgraph_get()
  tree=b16.tree(*b16.geom(o['0972'],dg))
  p,f=b16.geom(o['0937'],dg)
  me=o['0937'].evaluated_get(dg).data
  x=np.array([v.vector.x for v in me.attributes['V523_Roll'].data])
  G[tag+str(t)]=p;G[tag+'x']=x;G[tag+'f']=f
  if t==171 and tag=='current':
   G['uv']=np.array([l.uv[:]for l in me.uv_layers['KS_Textile541'].data])
  md=np.array([[tree.find_nearest(Vector(vv))[3]for vv in p[I]]for I in a])
  d[f'F{t:03}']={'distances':md.tolist(),'median':np.median(md,axis=1).tolist(),'min':md.min(1).tolist(),'max':md.max(1).tolist()}
  print(t,tag,'median',np.median(md,axis=1).round(4),'range',md.min(1).round(3),md.max(1).round(3),flush=True)
 R0['data'][tag]=d
np.savez(T/'fitNeckFormalData.npz',**G)
(T/'fitNeckReadback.json').write_text(json.dumps(R0,indent=1),'utf8')



