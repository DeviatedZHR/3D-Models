from pathlib import Path
import bpy,sys,numpy as np,json,time
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]; P=R.parent;U=R/'Temp';A=R/'Audit'
C=bpy.context;B=bpy.data
def load():
 bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.6/Blender').glob('*.blend'))),load_ui=False)
 sc=next(s for s in B.scenes if s.get('trial')=='U1')
 C.window.scene=sc;sc.frame_set(0);C.view_layer.update()
 a=next(o for o in sc.objects if o.type=='ARMATURE')
 return sc,a
sys.path.insert(0,str(Path(__file__).parent))
import rig537 as r
sc,a=load()
names,m,loc=r.sample(sc,a)
grp={}
for n in names:
 if n in r.mapping():continue
 b=a.data.bones[n];i=names.index(n);j=names.index(b.parent.name)
 d=np.linalg.inv(m[:,j])@m[:,i]
 e=np.max(np.abs(d-d[0]),axis=(1,2))
 if n.startswith('Drape'):k='Drape'
 elif n.startswith('DEF-'):k='Dress'
 elif n.startswith('Hair'):k='Hair'
 elif n.startswith('V36'):k='Mount'
 else:k='other'
 grp.setdefault(k,[]).append((n,round(float(e.max()),6)))
for k,x in grp.items():print(k,len(x),len([z for z in x if z[1]>1e-4]),max(v for n,v in x))
