"""Blender CLI. Isolate the fabric treatment using identical V49 rest meshes for both looks.
No file is saved over a blend. 'Unlit' applies to shared-atlas and lining materials only.
"""
from pathlib import Path
import sys,math
import bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from fabric50 import apply
base=here.parents[1]/'V49'/'Model'/'Blender'/'game.blend'
out=here/'Compare'
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1)
s.cycles.device='CPU';s.cycles.samples=5;s.cycles.seed=49;s.cycles.use_animated_seed=False
s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=10
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.film_transparent=True;s.render.resolution_x=900;s.render.resolution_y=584;s.render.resolution_percentage=100
s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.threads_mode='FIXED';s.render.threads=4
s.render.use_persistent_data=True
cam=bpy.data.cameras.new('Fabric comparisons');o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o)
cam.type='ORTHO';cam.ortho_scale=1.04;cam.clip_end=50;s.camera=o
mats={j:bpy.data.objects['Game_%04d'%k].data.materials[0] for j,k in [(10,940),(19,938),(12,941),(13,937),(54,943)]}
def render(label):
    for view,sign in [('Front',-1),('Back',1)]:
        f=out/(label+'-'+view+'.png')
        o.location=(-.014,sign*5,1.132);o.rotation_euler=(math.pi/2,0,math.pi if sign>0 else 0)
        s.render.filepath=str(f);bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True,scene=s.name)
        print('FINISHED',f.name,flush=True)
def override(disable):
    for j,m in mats.items():
        tree=m.node_tree;nodes=tree.nodes
        surface=next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface']
        if disable:
            tree.links.new(nodes.get('Mix Shader').outputs[0],surface)
            nodes.remove(nodes.get('Unlit'))
        else:
            em=nodes.new('ShaderNodeEmission');em.name='Unlit'
            if j==54:em.inputs[0].default_value=m.diffuse_color
            else:tree.links.new(next(n for n in nodes if n.type=='TEX_IMAGE').outputs[0],em.inputs[0])
            tree.links.new(em.outputs[0],surface)
for ver in ('V49','V50'):
    if ver=='V50':apply()
    render(ver+'-Lit')
    override(False);render(ver+'-Albedo');override(True)
# Incidence/view response and material ID as linear channels. Never used for beauty frames.
s.view_settings.view_transform='Raw';s.render.dither_intensity=0
s.cycles.use_denoising=False;s.cycles.samples=3
for m in bpy.data.materials:
    if not m.node_tree:continue
    t=m.node_tree;nodes=t.nodes;surf=next((n.inputs['Surface'] for n in nodes if n.type=='OUTPUT_MATERIAL'),None)
    if surf is None:continue
    em=nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(0,0,0,1)
    t.links.new(em.outputs[0],surf)
    if m not in mats.values():continue
    key=next(k for k,mat in mats.items() if m==mat)
    q=nodes.new('ShaderNodeCombineXYZ')
    q.inputs[0].default_value={10:30,19:85,12:140,13:195,54:250}[key]/255.
    geom=nodes.new('ShaderNodeNewGeometry')
    light=next(n for n in nodes if n.type=='GROUP' and '光照方向' in n.node_tree.name)
    for col,direction in [(1,light.outputs[0]),(2,geom.outputs['Incoming'])]:
        dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
        t.links.new(geom.outputs['Normal'],dot.inputs[0]);t.links.new(direction,dot.inputs[1])
        norm=nodes.new('ShaderNodeMath');norm.operation='MULTIPLY_ADD';norm.inputs[1].default_value=.5;norm.inputs[2].default_value=.5
        t.links.new(dot.outputs['Value'],norm.inputs[0]);t.links.new(norm.outputs[0],q.inputs[col])
    t.links.new(q.outputs[0],em.inputs[0])
render('Incidence')
