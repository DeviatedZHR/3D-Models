import sys,bpy,json,math,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'v385'
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(v/'B.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
s.frame_set(740)
b=B['Properties_Character_Human']
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def xyz(z):return [round(x,1)for x in np.array(z)*1000]
print(list(b.items())[:60])
for z in B:
 if z.name.endswith('.L')and any(t in z.name for t in ['UpperArm','Shoulder','Elbow','ForeArm','Wrist','Clavicle']):print(z.name,xyz(z.head),xyz(z.tail),[c.name for c in z.constraints][:3])
for o in s.objects:
 if '肩'in o.name or '臂'in o.name or '袖'in o.name:print(o.name, o.type,len(o.data.vertices)if o.type=='MESH' else 0)
print('sticky',[c.data_path for l in r.animation_data.action.layers for st in l.strips for g in st.channelbags for c in g.fcurves if 'Sticky'in c.data_path])