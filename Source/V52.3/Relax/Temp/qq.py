from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
W=D.parent
sys.path.insert(0,str(D))
sys.path.insert(0,str(W/'Tools'))
sys.path.insert(0,str(D/'Temp'))
from trial import *
from studio import names
import bpy
probe=W/'Tools/build.py'
ns={'__file__':str(probe)}
code=probe.read_text('utf-8-sig').split("if 'relax'in args:")[0]
assert 'save_as_mainfile' not in code
exec(compile(code,str(probe),'exec'),ns)

for k in ['G3','G2','G1','F2']:
 s=bpy.data.scenes[names['A'+k]]
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 tags=['0937','0938','0939','0940','0943','0954','0958','0974','0972','0000','0957','Dress']
 q=lambda:{n:v for n,v in meshes(s).items() if n in tags}
 rig=next(o for o in s.objects if o.type=='ARMATURE')
 rot=lambda a:rotate(rig,a,a,0,0,a)
 rot(0.)
 base=q();hits0=audit(base)
 rotate(rig,18,21,-1,-11,21)
 raw=q()
 g=desired(base,raw)
 hits=audit(g)
 print(k,[(p,len(a[0]))for p,a in hits.items()if p not in hits0],[(p,len(a[0]))for p,a in hits.items()if p in hits0 and len(a[0])>len(hits0[p][0]) and p.split('/')[0]!=p.split('/')[1]],flush=True)

 if k in ['F2','G3']:
  f={n:v for n,v in g.items() if n in ('0939','0937','0972','0940','0943','0958','0954','0974')}
  u,f0=f['0954']
  p0={n:BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True) for n,(p,t) in f.items() if n!='0954'}
  for dx in [0.,-1.,-2.,-3.,-4.]:
   for dy in [0.,1.,-1.]:
    for dz in [0.,2.,4.,6.,-2.,-4.]:
     tree=BVHTree.FromPolygons((u+[dx,dy,dz]).tolist(),f0.tolist(),all_triangles=True)
     h=sum(len(tree.overlap(t)) for t in p0.values())
     if h<=14:print(k,dx,dy,dz,h)

