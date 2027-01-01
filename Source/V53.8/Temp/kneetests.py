import sys, numpy as np,bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.7'/'Tools')]
from case537 import *
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2');activate(sc,0);oo=ids(sc)
src=next((a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700),None)
skin=oo['0972'];arm=next(m.object for m in skin.modifiers if m.type=='ARMATURE')
import knee538
print("APPLY",knee538.apply(sc,oo,src))
copy=skin.copy();sc.collection.objects.link(copy)
for m in list(copy.modifiers):
 if m.type=='MASK':copy.modifiers.remove(m)
w=np.load(R.parent/'V53.7/Temp/K2.npy',mmap_mode='r')[:,94683:106686]
b=np.load(R.parent/'V53.7/Temp/K2_bones.npz')
for f in [0,140,150,160,163,171]:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 q=coords(copy,dg)
 d=np.linalg.norm(q-w[f],axis=1)
 a=src.pose.bones['左足D'];b0=src.pose.bones['左ひざD'];print('rot diff',a.matrix.to_quaternion().rotation_difference(b0.matrix.to_quaternion()).angle,[(m.name,m.mask_constant)for m in skin.modifiers if m.type=='VERTEX_WEIGHT_MIX'])
 print('delta',f,d.max(),np.argmax(d),w[0,np.argmax(d)],(d>.01).sum())
 if f==160:
  j=b['heads'][f,b['names'].tolist().index('DEF-Knee_1.L')]
  for idx in (2379,2370,2363,2318,2317,2316,2314,2329,2325,2326):
   print(idx,w[f,idx].round(1),q[idx].round(1),np.linalg.norm(q[idx]-j).round(1))
 obj=parts(oo,dg,['0972','0959','0960','Dress','0940'])
 tri={n:tree(*u)for n,u in obj.items()}
 print('hits',[(n,len(hits(tri[n],tri['0972'])))for n in tri if n!='0972'])
 print('self',len(selfcheck(tri['0972'],obj['0972'][1])))
 np.save(R/('Temp/knees%d.npy'%f),q)

