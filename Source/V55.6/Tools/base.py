"""V55 matched shots, adapted from baseline17/cam.py, poses.py and OpenCloth541B/studio.py. Never save comparison settings over a production scene."""
from pathlib import Path
import sys,bpy,math,json,time,hashlib
from mathutils import Vector,Matrix,Euler
from math import radians
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:]; tag=args[0]; detail=int(args[1]); mode=args[2]
path=root/'V55.5/Blender/基石少女-V55.5-N1.blend' if mode in ('create','test','base') else base/('Temp' if tag.startswith('T') else 'Blender')/('基石少女-V55.6-'+tag+'.blend')
if mode=='read' and 'probe_path' in globals():path=Path(probe_path).resolve(strict=True)
if mode in ('create','test','base'):assert hashlib.sha256(path.read_bytes()).hexdigest()=='163a6ce5c5f5c676ff5119e9764275f1eb04a82759611211dcc421e3370390cd'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354)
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

def tool(n):return (base/'Tools'/(n+'.py')).read_text('utf8')
exec(tool('actions'))
carrier=bpy.data.objects['N1 · 步行位移']
