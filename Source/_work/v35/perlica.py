import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
b=v.parent/'shared/v30';ref=v.parent/'shared/v31'
def link(d):
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);return o
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'References/Perlica.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.use_compositing=False;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.eevee.taa_render_samples=12
print('LIGHT',[(o.name,o.data.type,o.data.energy) for o in s.objects if o.type=='LIGHT'],s.view_settings.view_transform,flush=True)
C=link(bpy.data.cameras.new('33 | Orthographic'));s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
marks={k:(720,1080,(0,0,.839),1.837,az,el) for k,az,el in [('front',0,0),('back',180,0),('R45',45,0),('L45',-45,0),('L90',-90,0),('R90',90,0),('L30',-30,0),('R30',30,0),('over',0,24),('under',0,-19)]}
marks.update({
'chest':(1024,832,(0,0,1.225),.588,0,0),'dress':(960,868,(0,0,.94),.636,0,0),
'sleeve':(972,968,(.267 if tag!='PMX' else .293,.00,1.179 if tag!='PMX' else 1.202),.575,24,3),
'cuff':(896,784,(-.37 if tag!='PMX' else -.426,.0,1.04 if tag!='PMX' else 1.073),.331,-36,-15),
'socks':(752,914,(0,0,.30),.659,20,0),'shoes':(972,660,(0,-.035,.091),.390,-32,17),
'collar':(992,680,(0,-.019,1.314),.438,-22,6),'waist':(990,823,(0,-.08,1.042),.432,26,2)})
marks.update({'H'+k:(798,824,(0,.007,1.527),.400,az,el) for k,az,el in [('front',0,0),('L30',-30,0),('R30',30,0),('L45',-45,0),('R45',45,0),('L90',-90,0),('R90',90,0),('back',180,0),('over',0,28),('under',0,-19),('backL',-135,0),('backR',135,0)]})
marks.update({'torso':(1024,918,(0,0,1.388),.650,0,0),'legs':(644,1012,(0,0,.512),1.035,0,0),'legside':(644,1012,(0,0,.512),1.035,90,0),'leg45':(644,1012,(0,0,.512),1.035,45,0),'nape':(910,680,(-.060,.026,1.470),.292,-110,-3),'temple':(900,686,(-.05,-.032,1.523),.275,-32,4),'bangs':(1036,652,(0,-.032,1.566),.285,0,0),'face':(920,930,(0,-.01,1.526),.313,0,0)})

marks.update({
'ring':(856,820,(-.460 if tag!='PMX' else -.506,.019,.917 if tag!='PMX' else .990),.276,-134,8),
'ankle':(760,1016,(0,.015,.306),.642,0,0),
'fasten':(960,772,(-.027,-.032,1.05),.474,-24,5),
'fashion':(922,1134,(0,0,1.192),1.045,0,0),
'mid':(908,968,(0,.0,1.032),.756,0,0),
'trim':(1050,924,(.017,-.025,1.169),.444,0,0),
'hip':(880,978,(0,0,1.00),.694,-33,0),
'bow':(884,856,(0,-.06,1.249),.284,-10,8),
'belt':(892,954,(0,.048,1.054),.472,153,5),
'join':(952,876,(-.27,.025,1.20),.526,-38,13),
'forearm':(992,840,(.383 if tag!='PMX' else .425,.026,1.018 if tag!='PMX'else 1.063),.495,32,15),
'knees':(960,1000,(0,0,.583),.538,0,0),
'kneeangle':(960,1000,(0,0,.583),.538,-40,0),
'locking':(916,820,(0,.02,1.445),.367,138,-15),
'underhair':(916,820,(0,.02,1.445),.367,-128,-14),
'mirror':(980,1090,(0,.02,1.314),.82,-42,0)
})
marks.update({'eyes':(1200,504,(0,-.05,1.509),.178,0,0),'wing':(840,1024,(.267,.12,.856),.683,153,4),'plume':(880,1024,(0,.07,.896),1.14,180,0),'iris':(1040,642,(-.037,-.045,1.507),.101,-16,1),'clasp':(936,900,(-.002,-.095,1.248),.178,6,5),'studio':(1020,1260,(0,0,1.417),.571,-24,4)})
for k,(w,h,ct,scale,az,el) in marks.items():
 if 'all' not in args and k not in args and not ('heads' in args and k.startswith('H')):continue
 out=v/'views'/(tag+('_N' if 'neutral' in args else '_R' if 'flip' in args else '_C' if 'clay' in args else ''))/(k+'.png');out.parent.mkdir(exist_ok=True,parents=True)
 s.render.resolution_x=w;s.render.resolution_y=h;C.data.ortho_scale=scale
 R=Euler((math.radians(90-el),0.,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(ct)+R@Vector((0,0,2.7));s.render.filepath=str(out)
 bpy.ops.render.render(write_still=True,scene=s.name);print('RENDERED',k,flush=True)
s.render.use_persistent_data=False