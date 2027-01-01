from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom
R=ROOT541;T=R/'Temp'
h=hashlib.sha256(out.read_bytes()).hexdigest()
assert h.startswith('6d1626b7')
s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
ob=o['0940'];pt,ft=geom(ob,dg)
tmp=ob.copy()
s.collection.objects.link(tmp)
idx=[248,251,252,253,254,255,259,270,271,272,273,274,275,277,279,281,317]
outs=[]
l=[m.show_viewport for m in ob.modifiers]
saved=None;orig=idx
for j in range(len(l)-1,-1,-1):
 if not l[j]:continue
 if j<len(l)-1:
  for m in list(tmp.modifiers)[j+1:]:
   tmp.modifiers.remove(m)
 C.view_layer.update()
 p,f=geom(tmp,C.evaluated_depsgraph_get())
 if j==len(l)-1:
  assert np.max(abs(p-pt))<.001
 if tmp.modifiers[j].type=='WELD':saved=p[idx]
 if len(p)>len(pt)and orig==idx:
  dd=np.linalg.norm(saved[:,None,:]-p[None,:,:],axis=2)
  orig=np.argmin(dd,axis=1).tolist()
  print('before weld',orig,dd.min(1).round(3),flush=True)
  for k,i in zip(idx,orig):
   v=ob.data.vertices[i]
   print('matched',k,i,[(ob.vertex_groups[g.group].name,round(g.weight,3))for g in v.groups if g.weight>.001])
 outs.append((tmp.modifiers[j].name,p[orig].copy()))
bpy.data.objects.remove(tmp,do_unlink=True)
keys=ob.data.shape_keys.key_blocks
P=np.array([keys[0].data[i].co[:]for i in orig])*1e3
pre=[('Basis',P.copy())]
for key in list(keys)[1:]:
 if not abs(key.value)>1.e-5:continue
 dd=np.array([(key.data[i].co-key.relative_key.data[i].co)[:]for i in orig])*1000*key.value
 P+=dd;pre.append((key.name,P.copy()))
outs=pre+outs[::-1]
np.savez(T/'chestDiagFlow.npz',sha=h,idx=idx,orig=orig,names=np.array([q[0]for q in outs]),p=np.array([q[1]for q in outs]))
