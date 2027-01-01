from pathlib import Path
import math,sys,bpy,json,runpy
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'v36/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
r=s.objects['RIG_FEMEND'];L=s.objects['13 · Studio']
ctrl=bpy.data.objects.new('37 · 表情与视线',None);s.collection.objects.link(ctrl);ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=.032;ctrl.location=(.248,-.103,1.52);ctrl.rotation_euler.x=1.5708;ctrl.show_in_front=True;ctrl.show_name=True
names=dict(gazeX='视线 · 正值向画面右',gazeY='视线 · 正值向上',blink='眨眼 · 闭合量，配合 joy 切换笑眼',smile='微笑',joy='开心',surprise='惊讶',puzzled='疑惑',focus='认真',aa='啊 · 张口',ee='咿 · 展唇',oh='哦 · 圆唇')
for k,n in names.items():
 ctrl[k]=0.0;ctrl.id_properties_ui(k).update(min=-1 if k.startswith('gaze') else 0,max=1,default=0.,description=n,precision=3)
report={}
for key in ['lids/apply','mouth/apply','light/apply','iris']:
 report[key]=runpy.run_path(str(v/(key+'.py')))['apply'](s,ctrl)
orig=r.animation_data.action;orig.use_fake_user=True;dup=orig.copy();r.animation_data.action=dup;dup.name='37 · 头颈 · 保留 1–385 原绑定测试'
# Controls lead the head on a shift in attention. The closing phase is shorter than the opening.
def keys(o,k,arr):
 for t,a in arr:
  o[k]=float(a);o.keyframe_insert(data_path='["'+k+'"]',frame=t,group='37 · '+('灯光' if o==L else names[k]))
keys(ctrl,'gazeX',[(401,0),(410,0),(415,-.83),(422,-.75),(439,-.10),(448,-.17),(454,.81),(465,.72),(479,.17),(491,.13),(495,-.43),(505,-.24),(512,.03),(521,0),(527,.36),(535,.16),(547,.17),(554,-.28),(561,0),(578,0),(587,.17),(600,.06),(609,-.2),(620,-.06),(630,0),(664,0)])
keys(ctrl,'gazeY',[(401,0),(409,.01),(415,-.28),(422,-.18),(439,.29),(448,.36),(453,.12),(459,-.03),(477,.13),(490,.08),(495,.50),(506,.43),(512,.06),(522,0),(527,.72),(539,.33),(549,.06),(556,-.58),(566,-.08),(574,.0),(583,.19),(600,.03),(610,-.02),(624,0),(664,0)])
keys(ctrl,'blink',[(401,0),(418,0),(420,.49),(422,1),(423,1),(426,.29),(430,0),(452,0),(455,1),(459,.18),(463,0),(469,.12),(473,1),(477,1),(482,.18),(487,0),(510,0),(513,.88),(518,0),(549,0),(553,1),(560,1),(564,.33),(568,0),(602,0),(605,1),(609,.18),(612,0),(664,0)])
for k,ts in dict(smile=[(401,0),(427,0),(440,1),(449,1),(465,0),(568,0),(577,.70),(588,.08),(613,.07),(620,.65),(630,0),(664,0)],joy=[(401,0),(454,0),(467,.99),(479,1),(492,0)],surprise=[(401,0),(488,0),(498,.94),(503,.86),(514,0)],puzzled=[(401,0),(510,0),(522,1),(529,.91),(541,0)],focus=[(401,0),(530,0),(541,1),(547,.95),(556,0)],aa=[(401,0),(578,0),(584,.97),(586,.84),(592,0),(607,0),(612,.65),(617,0)],ee=[(401,0),(585,0),(592,1),(595,.85),(600,0)],oh=[(401,0),(596,0),(601,1),(604,.88),(610,0)]).items():keys(ctrl,k,ts)
ctrl.animation_data.action.name='37 · 注视、表情与发音'
for i,axis in enumerate('XYZ'):
 k='Key'+axis+'34';x=L[k]
 keys(L,k,[(401,x),(630,x),(646,Vector((.827,-.39,.481)).normalized()[i]),(650,Vector((.827,-.39,.481)).normalized()[i]),(664,x)])
L.animation_data.action.name='37 · 尾段主光换向'
for t,yaw,nod,tilt in [(401,0,0,0),(413,0,0,0),(424,-13,4,1),(440,-29,-2,4),(449,-28,-3,3),(462,5,3,0),(473,27,5,-4),(482,26,2,-5),(490,19,0,-3),(500,6,-6,0),(507,3,-4,1),(521,0,0,0),(529,-7,-3,8),(543,-11,4,0),(550,-9,4,0),(558,0,7,0),(570,0,0,0),(578,0,-1,0),(590,7,1,-1),(600,8,-2,0),(608,3,4,1),(618,-4,-1,2),(630,0,0,0),(664,0,0,0)]:
 for bn,w in [('FK-Neck',.27),('FK-Head',.73)]:
  pb=r.pose.bones[bn];pb.rotation_quaternion=Euler(tuple(math.radians(a*w) for a in (nod,yaw,tilt)),'XYZ').to_quaternion();pb.keyframe_insert(data_path='rotation_quaternion',frame=t,group=bn)
marks={401:'自然',415:'视线先行',422:'眨眼',440:'微笑',467:'开心',474:'笑眼',498:'惊讶',522:'疑惑',543:'认真',557:'垂眸闭眼',575:'复睁',584:'啊',592:'咿',601:'哦',630:'主光左',648:'主光右',664:'复位'}
for t,n in marks.items():s.timeline_markers.new('37 / '+n,frame=t)
s.name='01 · 基石少女 V37 · 表情与视线';s.frame_start=401;s.frame_end=664;s.render.fps=24;s.render.fps_base=1.;s.use_preview_range=False
s.frame_set(401);bpy.context.view_layer.update()
cam=bpy.data.objects.new('37 · 表情验收机位',bpy.data.cameras.new('37 · 近景'))
s.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=.465
cam.location=(0,-2.71,1.474);cam.rotation_euler=(math.pi/2,0.,0.)
cam.data.clip_start=.01;cam.data.clip_end=12
s.camera=cam;s.render.resolution_x=864;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.use_border=False;s.render.use_crop_to_border=False;s.render.use_motion_blur=False
s.render.film_transparent=True;s.render.use_sequencer=False;s.render.use_compositing=False
s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=True
s.render.filepath='//renders/portrait_';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.gamma=1.;s.view_settings.exposure=0.
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
for o in bpy.context.selected_objects:o.select_set(False)
ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='PROPERTIES' and not a.spaces.active.pin_id:a.spaces.active.context='OBJECT'
txt=bpy.data.texts.new('00 · V37 使用与保留项')
txt.write("""基石少女   /   V37  目光和表情
01 场景，24 fps。401–664 表情演示，1–385 保留原绑定动作。停在 401 帧为标准 A 站姿。
选中「37 · 表情与视线」，在物体属性的自定义属性调节。已设关键帧，修改请插入关键帧，或在动作编辑器断开此控制器的演示动作后自由试调。
gazeX / gazeY 控制共同视线，正值向画面右 / 上。lidRest 为静息轻合量，设为 0 且所有表情及注视归零可复现 V36 原眼睑开度。
blink 为闭合，joy 与 blink 同时拉满会切换为笑眼。smile 微笑、joy 开心、surprise 惊讶、puzzled 疑惑、focus 认真。aa / ee / oh 分别对应啊、咿、哦。建议混合时同类控制权重和不超过 1。
HeadLightX/Y/Z 为只读测量。13 · Studio 上的 KeyX34/Y34/Z34 为场景主光方向，转头和主光换向会影响颊面、眼窝、鼻影与虹膜镜点。用 Cycles 渲染预览。
原 V36 骨架动作另存于 36 · 绑定测试。衣物、头发没有加入新的物理模拟。服装来自宁嗲我叫那路多《白毛少女》。所有原署名和使用约束继续有效，仅个人本地学习。""")
report.update(action=dup.name,markers=marks)
(v/'features.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str),encoding='utf8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'master.blend'),compress=True,relative_remap=False)
