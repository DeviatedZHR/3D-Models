"""V54 M1 sample plates. Evaluate two physical fabric shaders on the same draped mesh in Cycles."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'Temp'
info=json.loads((ROOT/'Weave'/'weave533.json').read_bytes())
# Rebuild with "blender -b --factory-startup --offline-mode -P Tools/samples54.py".
# Then run Tools/samples54.ps1 -Publish. Artwork uses the printed dimensions of M1.
WORK.mkdir(parents=True,exist_ok=True)
assert info['size_px']==1024 and info['tile_mm']==32 and info['pitch_mm']==.4
for name,color,rough,strength,p2p in [('SnowSatin','F5F1F6',.39,.55,18.60),('CobaltTwill','203775',.52,.70,25.21)]:
    spec=info['sets'][name];params=spec['parameters']
    assert (params['srgb'],params['rough'],params['strength'])==(color,rough,strength)
    assert round(spec['checks']['peak_to_peak_microns'],2)==p2p
    for item in spec['maps'].values():
        fn=ROOT/'Weave'/item['file']
        if hashlib.sha256(fn.read_bytes()).hexdigest()!=item['sha256']:
            raise RuntimeError(str(fn)+' differs from M1 manifest')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.render.use_persistent_data=True
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA';p.refresh_devices()
for d in p.devices:d.use=d.type=='CUDA'
s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
s.cycles.samples=8 if draft else 16
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.max_bounces=3;s.cycles.glossy_bounces=1;s.cycles.diffuse_bounces=1
s.cycles.use_adaptive_sampling=False
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-1.45
s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.16,.19,.25,1)
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.40
camera=bpy.data.cameras.new("Orthographic")
camera.type='ORTHO';camera.clip_start=.001;camera.clip_end=3.
cam=bpy.data.objects.new('Orthographic',camera)
s.collection.objects.link(cam);s.camera=cam
def strip(name,xyz,target,watts,width,height,color):
    a=bpy.data.lights.new(name,type='AREA')
    a.shape='RECTANGLE';a.energy=watts;a.size=width;a.size_y=height;a.color=color
    o=bpy.data.objects.new(name,a);s.collection.objects.link(o)
    o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
strip('Key',(-.20,.115,.047),(0,0,0),3.05,.055,.17,(1,.96,.92))
strip('Fill',(.095,-.013,.26),(0,0,0),.28,.22,.21,(.85,.90,1))
strip('Edge',(.155,.075,.037),(0,0,0),.73,.038,.23,(.83,.92,1))
# Coordinates in mm. A profiled extrusion with softly changing tension and asymmetric rounded creases.
def cloth():
    m,n=512,112
    a=np.linspace(-123,123,m)
    b=np.linspace(-117,117,n)
    t,w=np.meshgrid(a,b,indexing='xy')
    theta=np.radians(28);co,si=np.cos(theta),np.sin(theta)
    x=t*co-w*si;y=t*si+w*co
    phase=(t-.14*w+4.1*np.sin((w-12)/32+.012*t))/58*2*np.pi
    z=(8.6+1.7*np.sin(w/33+t/51))*np.sin(phase)+1.98*np.sin(phase*2+.55)+2.4*np.sin((t+.70*w)/21)+.44*np.sin(3*phase)
    # Arclength UV in each ruling. Preserve 32 mm fabric repeat across the folded surface.
    def length(v,axis):
        q=np.sqrt(np.diff(v,axis=axis)**2+np.diff(z,axis=axis)**2)
        return np.concatenate((np.zeros_like(np.take(v,[0],axis=axis)),np.cumsum(q,axis=axis)),axis=axis)
    long=length(t,1);long-=long[:,[m//2]]
    cross=length(w,0);cross-=cross[[n//2],:]
    u=(long*.98-cross*.199)/info['tile_mm'];v=(long*.199+cross*.98)/info['tile_mm']
    j=np.arange(m*n).reshape(n,m)[:-1,:-1].ravel()
    faces=np.stack([j,j+1,j+1+m,j+m],1)
    mesh=bpy.data.meshes.new('Draped test surface')
    mesh.from_pydata((np.stack([x,y,z],2).reshape(-1,3)*.001).tolist(),[],faces.tolist())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    uv=mesh.uv_layers.new(name='32mm')
    uv.data.foreach_set('uv',np.stack([u,v],2).reshape(-1,2)[faces].astype('f').ravel())
    mesh.update()
    o=bpy.data.objects.new('Drape',mesh);s.collection.objects.link(o)
    return o
def material(name):
    spec=info['sets'][name];p=spec['parameters']
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value=1.45
    shader.inputs['Sheen Weight'].default_value=.115 if name=='SnowSatin' else .058
    shader.inputs['Sheen Roughness'].default_value=.37 if name=='SnowSatin' else .52
    def texture(k):
        a=nodes.new('ShaderNodeTexImage');item=spec['maps'][k]
        a.image=bpy.data.images.load(str(ROOT/'Weave'/item['file']))
        a.image.colorspace_settings.name=item['space']
        a.extension='REPEAT';a.interpolation='Linear'
        return a.outputs['Color']
    links.new(texture('BaseColor'),shader.inputs['Base Color'])
    links.new(texture('Roughness'),shader.inputs['Roughness'])
    norm=nodes.new('ShaderNodeNormalMap');norm.uv_map='32mm'
    norm.inputs['Strength'].default_value=p['strength']
    links.new(texture('NormalGL'),norm.inputs['Color'])
    links.new(norm.outputs['Normal'],shader.inputs['Normal'])
    return mat
fabric=cloth()
for name in info['sets']:
    mat=material(name)
    if fabric.data.materials:fabric.data.materials[0]=mat
    else:fabric.data.materials.append(mat)
    for label,span,h,center in [('field',160.,548,(0,0)),('macro',16.,360,(-38.,0.))]:
        if 'macro' in args and label!='macro':continue
        s.cycles.samples=(8 if draft else 16) if label=='field' else (16 if draft else 24)
        s.cycles.use_denoising=True
        cam.location=(center[0]*.001,center[1]*.001,.35)
        camera.ortho_scale=span*.001
        s.render.resolution_x=768 if draft else 1440;s.render.resolution_y=round(s.render.resolution_x*h/1000.)
        s.render.filepath=str(WORK/('samples54_'+name+'_'+label+('_draft' if draft else '')+'.png'))
        print(name,label,flush=True);bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)

