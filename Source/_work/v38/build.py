import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))
s=load(v.parent/'v37/master.blend')
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;at(1)

name=args[0];motion=mod('move');motion['init'](s)
report={}
for module in ['shoulder/apply','shoulder/pin','hand/apply','hand/inner','tailor/apply','tailor/ribbon']:
 at(1);report[module]=mod(module)['apply'](s)
at(1);report['timeline']=motion['apply'](s)
report['wave']=mod('shoulder/wave')['apply'](s)
report['sit']=mod('shoulder/sit')['apply'](s)
for f in (149,757):mod('hand/apply')['key_fist'](s,f)
at(1);report['drape']=mod('skirt')['apply'](s)
at(1);report['local']=mod('joints')['apply'](s)
report['seat']=mod('chair')['apply'](s)
at(701)
s.name='01 · V38 基石少女 · 人体与衣装动态'
s.render.resolution_x=770;s.render.resolution_y=874;s.render.resolution_percentage=100
s.render.filepath='//renders/V38_'
cam=bpy.data.objects.new('38 · 动作全景',bpy.data.cameras.new('38 · 动作全景'));s.collection.objects.link(cam);s.camera=cam
cam.data.type='ORTHO';cam.data.clip_start=.01;cam.data.clip_end=12
for t in range(701,981):
 def ease(u,w):
  a=min(1.,max(0.,(t-u)/(w-u)));return a*a*(3-2*a)
 walk=ease(776,818)-ease(876,918)
 sit=ease(917,942)-ease(954,972)
 az= -36*(ease(702,719)-ease(731,749))+48*(ease(766,799)-ease(800,828))-52*(ease(845,861)-ease(867,894))+62*(ease(893,923)-ease(943,975))
 m=Euler((d(87),0,d(az))).to_matrix()
 cam.data.ortho_scale=1.846-.29*sit
 cam.rotation_euler=m.to_euler()
 cam.location=Vector((0,-.49*walk-.10*(ease(709,726)-ease(732,753))+.115*sit,.827-.153*sit))+m@Vector((0,0,2.7))
 for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=t)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=t)
s['V38']='701—980 • 身体与服装动态 • 24 fps'
txt=bpy.data.texts.new('00 · V38 使用说明')
txt.write("""01 场景  /  第 701—980 帧  /  24 fps
701 标准 A，727 前伸，742 屈肘，749 腕转，757 握拳，776 迈步，818 挥手，852 鞠躬，876 回步，918 落座，941 坐稳，954 起身，980 复位。
1—385 保留骨骼验收时间段，149 调整为新握拳。401—664 保留表情演示。回查 V37 时可将活动相机切换为「37 · 表情验收机位」。原 V36/V37 动作另存。
编辑 RIG_FEMEND 的 TORSO-Spine、双脚 IK、手腕和肘极点等原生动画控件。裙片校正按本次双脚固定、屈髋落座的骨盆下沉量插值，适用于该轨迹附近，不代表任意坐姿下的布料解算。双膝分别由上下腿夹角驱动，蓝缎及腰部由躯干前倾控制。确认驱动后可编辑各 38 形态键。
保留 V37 表情控制器、V36 绑定和原 31W 资料。原模型《白毛少女》宁嗲我叫那路多，个人本地学习，遵守原作者条款。未启动头发与衣物物理模拟。""")
at(701);save(name+'_design',report)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/(name+'.blend')),compress=True,relative_remap=False)
