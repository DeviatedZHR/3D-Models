import sys,bpy,numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src
bpy.ops.wm.open_mainfile(filepath=str(src['E']),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
name='T_actor_common_female_face_01_SDF.png.001'
with bpy.data.libraries.load(str(src['F']),link=False)as(a,b):b.images=[name]
im=b.images[0];print('IMG',im.name,im.size[:],im.colorspace_settings.name)
Y=np.empty(4*np.prod(im.size[:]),'f');im.pixels.foreach_get(Y);Y=Y.reshape(im.size[1],im.size[0],4)
print('range',Y.min((0,1)),Y.max((0,1)),Y.mean((0,1)))
for o in s.objects:
 if o.type=='LIGHT' or o.name in ['37 · 头部光照基准','37 · 表情与视线']:print(o.name,o.type,o.matrix_world.translation[:],o.matrix_world.col[2][:],o.data.type if o.type=='LIGHT' else '',[o.get('HeadLight'+i,None)for i in 'XYZ'],len(o.constraints))
face=s.objects['S_actor_endminf_face_01_lod0']
F=face.evaluated_get(bpy.context.evaluated_depsgraph_get())
M=F.data;X=np.array([(F.matrix_world@v.co)[:]for v in M.vertices])
print('xyz',X.min(0),X.max(0));print('source',face.matrix_world)
S=np.array([(x.vertex_index,M.uv_layers[0].data[x.index].uv.x,M.uv_layers[0].data[x.index].uv.y)for x in M.loops])
T=[]
for i in range(len(M.materials)):
 ids=np.array([l for f in M.polygons if f.material_index==i for l in f.loop_indices])
 if not len(ids):continue
 A=X[S[ids,0].astype(int)]
 print('MAT',i,M.materials[i].name,A.mean(0).round(5),A.min(0).round(4),A.max(0).round(4))
 if i==0:
  for x in np.arange(-.08,.081,.02):
   d=(A[:,0]-x)**2+(A[:,2]-1.5)**2+.25*(A[:,1]+.12)**2;k=np.argmin(d);u,v=S[ids[k],1:]
   print('sample',A[k].round(3),round(u,3),round(v,3),Y[int(v*1024),int(u*1024)].round(3))
   T.append([A[k].tolist(),u,v,Y[int(v*1024),int(u*1024)].tolist()])
(p/'samples.json').write_text(json.dumps(T))

