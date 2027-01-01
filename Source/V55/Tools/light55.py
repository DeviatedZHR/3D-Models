from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split("pref=bpy.context")[0])
from mathutils import Vector
G=[g for g in bpy.data.node_groups if g.name.startswith('55 · ')]
def lab(t,l):return next(n for n in t.nodes if n.label==l)
def gg(l):return next(t for t in G if t.name.startswith('55 · '+l))
def lamp():return next(o for o in s.objects if o.name.startswith('主光 · 天光'))
def measure():
 update()
 return dict(sun=list(lamp().matrix_world.col[2].xyz),world=[i.default_value for i in lab(gg('发丝主光'),'主光 · 与天光控制器联动').inputs],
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
for k,v in rep.items():print(k,v)
print('ctrl',[(g.name,len(g.animation_data.drivers) if g.animation_data else 0) for g in G])
(base/'Audit'/('light-'+tag+'.json')).write_text(json.dumps(rep,indent=1),'utf8')
