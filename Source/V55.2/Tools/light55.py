"""R1 lighting, eye drivers and studio controller check. Run -- R1 100 read."""
from pathlib import Path
import sys,bpy,math,json,time,hashlib
import mathutils,numpy as np
from mathutils import Vector,Matrix,Euler
from math import radians
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tag=args[0] if args else 'R1'
detail=int(args[1]) if len(args)>1 else 100
mode=args[2] if len(args)>2 else 'read'
assert tag.replace('-','').replace('_','').isalnum()
assert mode in ('read','temp','test')
(base/'Audit').mkdir(exist_ok=True)
if mode=='read':
 path=base/'Blender'/('基石少女-V55.2-'+tag+'.blend')
elif mode=='temp':
 path=base/'Temp'/(tag+'.blend')
else:
 path=root/'V55.1/Blender/基石少女-V55.1-F1.blend'
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(171)
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def avg(ps):return sum(ps,Vector())/len(ps)
def centers():
 f=evaluate(obj('0010'));m=f.data
 ids={i for p in m.polygons if p.material_index==1 for i in p.vertices}
 vs=[f.matrix_world@m.vertices[i].co for i in ids]
 return [avg([v for v in vs if v.x*sign>0]) for sign in [-1,1]]
def update():bpy.context.view_layer.update()
def face(b=0,smile=0,joy=0,x=0,y=0):
 for id in ('0010','0012','0422','0423'):
  o=obj(id);ks=o.data.shape_keys.key_blocks
  for n,v in dict(Blink=b,LidArc=1-abs(2*b-1),HappyLid=b*joy,Smile=smile,Joy=joy,LookUp=max(0,y),LookDown=max(0,-y),LookLeft=max(0,-x),LookRight=max(0,x)).items():
   if n in ks:ks[n].value=v
 update()
update()
assert mode!='test'
G=[g for g in bpy.data.node_groups if g.name.startswith(('55 · ','551 · ','552 · ','F1 · ','R1 · '))]
def lab(t,l):return next(n for n in t.nodes if n.label==l)
def gg(l):return next(t for t in G if t.name.startswith('55 · '+l))
def lamp():return next(o for o in s.objects if o.name.startswith('主光 · 天光'))
def measure():
 update()
 rim=next(o for o in s.objects if o.name.startswith('轮廓光 · 星蓝'))
 actual=list(rim.matrix_world.col[2].xyz)
 target=[i.default_value for i in lab(gg('银白发束'),'552 · 星蓝入射方向').inputs]
 energy=lab(gg('发丝主光'),'StudioBacklight').outputs[0].default_value
 assert np.allclose(target,actual,atol=1e-5) and abs(energy-min(1.,max(rim.data.energy/2.7,0.)))<1e-5
 return dict(actual_rim=actual,linked_rim=target,energy=energy,sun=list(lamp().matrix_world.col[2].xyz),world=[i.default_value for i in lab(gg('发丝主光'),'主光 · 与天光控制器联动').inputs],
   local=[i.default_value for i in lab(gg('头部光向'),'主光 × 头部逆旋转').inputs],
   iris=[lab(gg('虹膜'),n).outputs[0].default_value for n in ['blink','gazeX','gazeY']],
   invalid=[(g.name,d.data_path) for g in G if g.animation_data for d in g.animation_data.drivers if not d.driver.is_valid])
print('light',lamp().rotation_mode,[(d.data_path,d.driver.expression) for d in lamp().animation_data.drivers] if lamp().animation_data else '-',list(lamp().constraints))
print('cam',s.camera.name, s.camera.data.type,s.camera.data.ortho_scale,s.camera.data.lens, s.camera.matrix_world)
rep={}
for idx in (171,85,37,160):
 s.frame_set(idx);rep[str(idx)]=measure()
s.frame_set(171);face(.6,0.,.13,.4,-.3);rep['test']=measure()
studio=next(o for o in s.objects if o.name.startswith('13 · Studio'))
direction=Vector((.78605,-.53468,.31023)).normalized()
for k,v in zip('XYZ',direction):studio['Key'+k+'34']=float(v)
studio.update_tag()
s.frame_set(171)
rep['controller']=measure()
lamp().animation_data_clear()
for c in lamp().constraints:c.mute=True
lamp().rotation_mode='XYZ'
lamp().rotation_euler=direction.to_track_quat('Z','Y').to_euler()
s.frame_set(171);rep['reverse']=measure()
rim=next(o for o in s.objects if o.name.startswith('轮廓光 · 星蓝'))
rim.rotation_mode='XYZ';rim.rotation_euler=Vector((-.72,.51,.33)).normalized().to_track_quat('Z','Y').to_euler()
rim.data.energy=0.;s.frame_set(171);rep['rim_off']=measure()
rim.data.energy=2.7;s.frame_set(171);rep['rim_max']=measure()
assert rep['rim_off']['energy']==0. and rep['rim_max']['energy']==1.
assert np.linalg.norm(np.array(rep['171']['actual_rim'])-np.array(rep['rim_max']['actual_rim']))>.4
for k,v in rep.items():print(k,v)
print('ctrl',[(g.name,len(g.animation_data.drivers) if g.animation_data else 0) for g in G])
(base/'Audit'/('light-'+tag+'.json')).write_text(json.dumps(rep,indent=1),'utf8')
assert all(not v['invalid'] for v in rep.values())
assert max(np.linalg.norm(np.array(v['sun'])-np.array(v['world'])) for v in rep.values())<1.e-5
assert np.allclose(rep['test']['iris'],[.6,.4,-.3]) and rep['controller']['sun'][0]>.78
print('Light and iris controller checks passed.',flush=True)
