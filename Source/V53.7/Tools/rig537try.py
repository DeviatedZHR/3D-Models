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
sc,a=load();oo={o.name.split(' / ')[-1]:o for o in sc.objects if o.type=='MESH'}
snap=r.sample(sc,a)
print('sample',snap[1].shape,snap[2][160,0],flush=True)
source=r.apply(sc,oo,'K1' if 'K1' in sys.argv else 'K2')
for f in [0,1,13,37,130,140,150,160,171]:
 sc.frame_set(f);C.view_layer.update()
 p=np.array([b.matrix for b in a.pose.bones],'d')
 d=np.linalg.norm(p[:,:3,3]-snap[1][f,:,:3,3],axis=1)*1e3
 dr=np.linalg.norm(p[:,:3,:3]-snap[1][f,:,:3,:3],axis=(1,2))
 if f==0:
  print('scale',[(n,np.linalg.norm(snap[1][f,i,:3,:3],axis=0).round(3).tolist())for i,n in enumerate(snap[0])if i<6])
  print('wrong',[(n,round(float(d[i]),5),round(float(dr[i]),6))for i,n in enumerate(snap[0])if (d[i]>.001 or dr[i]>.00001) and not n.startswith('Hair')])
 print(f,'mm',d.max(),snap[0][np.argmax(d)],'rot',dr.max(),snap[0][np.argmax(dr)],'wr',np.linalg.norm(np.array(source.pose.bones['左手首'].head)-p[41,:3,3])*1e3,flush=True)
