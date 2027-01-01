import sys
from pathlib import Path
s=Path(__file__).resolve().parent
tools=s.parents[2]/'Tools'
sys.path.insert(0,str(tools));sys.dont_write_bytecode=True
from rig import *
import forge, validate as test,links
from mathutils.bvhtree import BVHTree
build=(tools/'build.py').read_text('utf8')
exec(build[build.index('def parts('):build.index('def trial(')])
load(dst)
ss={c['trial']:c for c in B.scenes}
a={}
for p in "RAUB":
 sc=ss[p+"R2"];o=piece(sc,"Metal");me=o.data.copy();o.data=me;forge.dress(o,3,3);C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 ia=parts(piece(ss[p+'C3'],'Metal'));ib=parts(piece(ss[p+'D3'],'Metal'));ic=parts(o)
 a[p]={'C3':ia,'D3':ib,'combo':ic,'new':list(ic.keys()-ia.keys()-ib.keys()),'joints':links.joints(sc),'hits':test.contacts(test.meshdata(sc),{'Metal','Seat','Pin'})['hits']}
 print('TEST',p,a[p]['new'],a[p]['joints'],a[p]['hits'],flush=True)
dump(s/'out.json',a)
local.update({'comp':(0,0,0,-80,1290,548),'obliq':(51,0,0,-80,1290,548),'profile':(90,0,0,-80,1290,548),'view':(16,21,0,-85,1300,560)})
for pose,key in [('R','r90'),('R','r45'),('R','view'),('R','macro'),('R','comp'),('U','comp'),('R','obliq'),('U','obliq')]:
 sc=ss[pose+'R2'];C.window.scene=sc;sc.frame_set(1);camera(sc,key)
 sc.cycles.samples=7;sc.render.resolution_percentage=83
 sc.render.filepath=str(s/(pose+'-'+key+'.webp'));C.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=sc.name)
