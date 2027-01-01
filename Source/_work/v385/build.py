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


s=load(v/'base.blend');env=mod('wind')['config']()
env['cached']=('solve' not in args)
s.name='01 · V39 基石少女 · 真人动捕 · 二次运动'
report={}
for sub in (['bake']if args[0]=='test'else ['sk/sim','trim/sim','wing/sim','bake']):
 print('START',sub,flush=True);at(701);q=mod(sub)['apply'](s,env);report[sub]=str(q)[:380];print('applied',sub,str(q)[:240],flush=True)
for n,t in [('39 · 风场与时序','wind.py'),('39 · 发组参数','hair.json'),('39 · 物理播放说明','intro.txt')]:
 txt=bpy.data.texts.new(n);txt.write((v/t).read_text('utf8')if(v/t).exists()else '')
s['V39 · 缓存范围']='701–1276 | 24 fps'
s['V39 · 数据来源']='原始PMX《白毛少女》宁嗲我叫那路多，仅供用户个人本地学习。'
for f in [701,727,941,980,1019,1090,1160]:
 at(f);print('face',f,np.round(P(sel('银发 · 11 主体')).min(0),2),'edge',np.linalg.norm(np.diff(P(sel('35 · 肩缝'))[[148,153]],axis=0)),flush=True)
at(701);s.frame_start=701;s.frame_end=1276;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/(args[0]+'.blend')),compress=True,relative_remap=False)
save(args[0]+'_build',report)
