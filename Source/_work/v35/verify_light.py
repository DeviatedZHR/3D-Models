import bpy,json,sys,hashlib
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
f=Path(sys.argv[-1]).resolve()
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
sun=s.objects['主光 · 天光'];lamp=s.objects['13 · Studio'];G=bpy.data.node_groups['34 · 光照方向']
mats={m.material for o in s.objects if o.type in ('MESH','CURVE') and not o.hide_render for m in o.material_slots if m.material and m.material.name.startswith(('34 ·','35 ·'))}
def trace(t):
 if t==G:return True
 return any(trace(n.node_tree) for n in t.nodes if n.type=='GROUP' and n.node_tree)
lit=sorted([m.name for m in mats if trace(m.node_tree)])
report=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),samples=[],total=len(mats),lit=lit)
def test():
 lamp.update_tag();bpy.context.view_layer.update();s.frame_set(s.frame_current)
 d=Vector(tuple(lamp['Key'+k+'34'] for k in 'XYZ')).normalized()
 value=next(n for n in G.nodes if n.type=='VALUE').outputs[0].default_value
 raw=Vector([io.default_value for io in next(n for n in G.nodes if n.type=='COMBXYZ').inputs])
 direction=(sun.matrix_world.to_quaternion()@Vector((0,0,1)))
 e=max((d-raw.normalized()).length,(d-direction).length,abs(value-lamp['StudioBacklight']))
 print('light test',d,raw,direction,value,'err',e,flush=True)
 assert e<2e-5
 report['samples'].append(dict(requested=list(d),sun=list(direction),shader=list(raw),rim=value,error=e))
test()
for arr in [(0,-1,.001,0),(.788,-.536,.311,1),(-.529547,-.358725,.768697,.5)]:
 for k,z in zip(['KeyX34','KeyY34','KeyZ34','StudioBacklight'],arr):lamp[k]=float(z)
 test()
assert len(lit)>=32 and all(x.driver.is_simple_expression and x.driver.is_valid for o in (sun,G) for x in o.animation_data.drivers)
(root/'light.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('LIGHT OK',len(lit),len(mats))