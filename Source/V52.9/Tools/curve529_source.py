"""Recover the unwarped, evaluated A-pose samples used by curve529_fit.py.
Run from the project root with Blender 5.3.1 in the background and no auto-exec.
The original V52.8 file is only opened. No edits are saved to it.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
tool=Path(__file__).resolve().parent
here=tool.parent/'Temp/curve';here.mkdir(parents=True,exist_ok=True)
parent=tool.parent.parent/'V52.8'
sys.path[:0]=[str(tool),str(parent/'Tools')]
import validate as test,forge,curve529 as c,bpy,numpy as np
from hashlib import sha256
origin=parent/'Blender/V52.8-基石少女.blend'
assert sha256(origin.read_bytes()).hexdigest()=='c0b13ee23daabe2c8ddb3419c2395238e9a2ef1ca7c9aca524247cb15c22929c'
bpy.ops.wm.open_mainfile(filepath=str(origin),load_ui=False,use_scripts=False)
sc=next(s for s in bpy.data.scenes if s['trial']=='AR2')
C=bpy.context;C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
for o in sc.objects:
 if o.type!='MESH':continue
 n=test.getid(o)
 if n in ['0972','Dress','0940','0937','0943','Metal','Seat','Pin','0948','0949','0950']:
  o.data=o.data.copy()
  if n=='Metal':forge.dress(o,3,3)
C.view_layer.update()
m=test.meshdata(sc);D={}
# The temporary index ramp on 0943 identifies vertices that are driven by the
# shared seam in the evaluated 0937 and 0940 meshes. The ramp is never saved.


for o in sc.objects:
 if o.type!='MESH':continue
 n=test.getid(o)
 p,f=m[n];p=p*[1000,-1000,1000]
 if n not in ['0972','Dress','0940','0937','Metal','0943','Pin','Seat','0948','0949','0950']:continue
 D['p'+n]=p;D['f'+n]=f
 if n in ['0972','Dress','0940','0937','0943']:
  q=c.xyz(o);D['q'+n]=q;D['desired'+n]=c.profile(q,n,3)
  if n=="0943":c.shift(o,np.arange(len(q))*.5)
bpy.context.view_layer.update()
for n,(p,f) in test.meshdata(sc).items():
 if 'q'+n not in D:continue
 e=p*[1000,-1000,1000]-D['p'+n]
 assert abs(e[:,1]*2-np.round(e[:,1]*2)).max()<.001
 D['blended'+n]=e[:,1]*2
for o in sc.objects:
 if o.type!='MESH':continue
 n=test.getid(o)
 if n not in ['0937','0940']:continue
 alt=[];p=D['p'+n]
 for poly in o.data.polygons:
  ids=list(poly.vertices)
  if len(ids)==4 and abs(p[ids].mean(0)[0])<89 and p[ids].mean(0)[2]>1240 and p[ids].mean(0)[2]<1375 and p[ids].mean(0)[1]>35:
   for j in range(4):alt.append(ids[:j]+ids[j+1:])
 D[n+'alt']=np.array(alt)
np.savez(here/'base.npz',**D)

