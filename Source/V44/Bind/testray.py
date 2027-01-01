"""Cycles comparison with a shoulder tracking camera. No edits to saved files."""
import bpy,math,numpy as np,sys
from mathutils import Vector,Euler
from pathlib import Path
p=Path(__file__).resolve().parent
outdir=p/'Frames';outdir.mkdir(exist_ok=True)
for role in ['制作母版','游戏运行版']:
 if '--game' in sys.argv and role=='制作母版':continue
 for v in ['V43']:
  src=p.parents[1]/v
  bpy.ops.wm.open_mainfile(filepath=str(next(src.glob('*-'+role+'.blend'))),load_ui=False,use_scripts=False)
  s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith(('01','40')))
  s.frame_set(1)
  G=role=='游戏运行版'
  u=s.objects['Game_0559' if G else '肩颈 · 挂领内侧']
  name='game' if G else 'master'
  sys.path.insert(0,str(p));import collar; key=collar.add(s,G)
  def coords():
   e=u.evaluated_get(bpy.context.evaluated_depsgraph_get())
   return np.array([e.matrix_world@v.co for v in e.data.vertices])
  init=coords()
  center=(abs(init[:,0])<.116)&(init[:,1]<.0)&(abs(init[:,2]-1.35)<.018)
  C=bpy.data.objects.new('QA · Shoulder',bpy.data.cameras.new('Tracking'));s.collection.objects.link(C);s.camera=C
  C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=10;C.data.ortho_scale=.324
  s.render.resolution_x=860;s.render.resolution_y=386
  for k,j in [('resolution_percentage',100),('film_transparent',True),('use_compositing',False),('use_sequencer',False),('use_motion_blur',False),('use_border',False),('use_crop_to_border',False)]:setattr(s.render,k,j)
  s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
  s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
  for frame,angle,el in [(1,0,14),(750,-32,13),(844,36,20),(1192,-25,13)]:
   out=outdir/f'{name}_{v}_{frame}.png'

   s.frame_set(frame)
   R=Euler((math.pi/2-math.radians(el),0,math.radians(angle))).to_matrix()
   target=Vector(coords()[center].mean(0))
   C.matrix_world=R.to_4x4();C.location=target+R@Vector((0,0,2.7));s.camera=C

   dg=bpy.context.evaluated_depsgraph_get()
   points={1:[(546,127),(545,128),(544,130),(547,130),(240,258),(238,253),(241,261),(242,245)],750:[(311,304),(311,301),(311,298),(312,270)],844:[(610,284),(612,286),(611,288),(607,290),(599,291),(610,276),(610,280),(611,278),(609,279),(612,279),(606,279),(596,282),(583,292),(590,280)],1192:[(276,280),(277,278),(275,275),(280,259)]}
   for x,y in points[frame]:
    pt=target+R@Vector(((x+.5-430)*.324/860,(193-y-.5)*.324/860,2.7))
    ok,loc,normal,j,ob,objmat=s.ray_cast(dg,pt,R@Vector((0,0,-1)),distance=4)
    print(name,frame,x,y,ob and ob.name,j,ob and (ob.data.materials[0].name if ob.data.materials else '-'),flush=True)
