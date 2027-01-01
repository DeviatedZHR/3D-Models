import sys,os,json,time,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
R8=Path(__file__).resolve().parents[1]; U8=R8/'Temp'; A8=R8/'Audit'; O8=R8/'Review';T8=R8/'Tools'
sys.path[:0]=[str(T8),str(R8.parent/'V53.7/Tools')]
from case537 import *
p7=next((R7/'Blender').glob('*.blend'));p8=R8/'Blender/基石少女-V53.8-衣层与屈膝.blend'
def srcarm(s):return next(a for a in s.objects if a.type=='ARMATURE'and len(a.data.bones)>700)
def begin(p=p7,trial='K2'):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 C.preferences.filepaths.save_version=0
 s=next(a for a in B.scenes if a.get('trial')==trial)
 activate(s,0)
 return s,ids(s),srcarm(s)
def chk(s,oo,f,log=True):
 activate(s,f);dg=C.evaluated_depsgraph_get()
 return checks(parts(oo,dg,std+['0972','0959','0960','0961','0963','0958','0954','0000']),log)
if __name__=='__main__':
 s,o,src=begin();dg=C.evaluated_depsgraph_get()
 print('name',src.name)
 for lab in ['0940','Dress','0972','0937','0943','0958','0938','0939','0953','0952','Metal','Seat','Pin','Cascade']:
  m=o[lab];v,f=geom(m,dg)
  print(lab,len(m.data.vertices),v.shape,len(f),v.min(0).round(1),v.max(0).round(1),[(u.name,u.type)for u in m.modifiers if u.show_viewport],sum(g.use_smooth for g in m.data.polygons),len(m.data.polygons),m.data.has_custom_normals,flush=True)
  if lab in ('Dress','0940'):
   b=np.array([list(e.vertices)for e in m.data.edges])
   np.savez(U8/(lab+'-geo.npz'),v=v,f=f,b=b)
 print([(x.name,x.get('id524')) for x in s.objects if x.get('surface53')])

