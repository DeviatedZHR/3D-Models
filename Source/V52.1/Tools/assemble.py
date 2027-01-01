from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from cloth import *
assert sha(src)==read(R/'V52/Audit/build.json')['sha256']
sc=open_scene(src)
sc.name=labels['V52'];sc['variant']='V52'
for s in list(B.scenes):
 if s!=sc:B.scenes.remove(s)
base={int(o.name[-4:]):o for o in sc.objects if o.name.startswith('Game_')};assert len(base)==128
p0=dict(np.load(R/'V52/Fit/fit-V52.npz'))
fp=np.load(R/'V51.1/Temp/tri.npz')
white=dict(np.load(D/'White/white.npz'));outer=dict(np.load(D/'Tailor/outer.npz'))
srcids={};charts={};changes={}
def co(seq):
 x=np.zeros((len(seq),3),'f');seq.foreach_get('co',x.ravel());return x
def group(name,objects=()):
 c=B.collections.new(name)
 for o in objects:c.objects.link(o)
 return c
def replace(i,key,p,mat=None):
 o=base[i].copy();m=o.data=base[i].data.copy();o.name=key+'_'+gam(i);m.name=o.name+' · 衣片'
 delta=p.astype(float)-p0[gam(i)]
 blocks=m.shape_keys.key_blocks if m.shape_keys else []
 for b in blocks:b.data.foreach_set('co',(co(b.data)+delta).astype('f').ravel())
 m.vertices.foreach_set('co',co(blocks[0].data).ravel() if blocks else p.astype('f').ravel())
 if m.shape_keys:m.shape_keys.update_tag()
 if mat:m.materials[0]=mat
 m.update();o['from']=gam(i);o['fit']=key
 return o
arm=base[972].modifiers[0].object
def table(i):
 if i in srcids:return srcids[i]
 o=base[i];pts=p0[gam(i)];f=fp['%04d'%i]
 tree=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True)
 w=[{o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0}for v in o.data.vertices]
 srcids[i]=(tree,w,pts,f);return srcids[i]
def skin(obj,panel,points):
 isdress=panel=='Dress';orig=None
 if isdress and (D/'White/origin.npz').exists():orig=dict(np.load(D/'White/origin.npz'))
 maps=[];values=[];direct=0
 opt=[947,975,946]if isdress else [944]
 for index,v in enumerate(points):
  if orig and int(orig['vertex'][index])>=0 and int(orig['source'][index])in opt:
   num=int(orig['source'][index]);j=int(orig['vertex'][index]);w=table(num)[1][j];ids=[j,j,j];b=[1.,0.,0.];direct+=1
  else:
   dist,num,hit=min((q[3],i,q)for i in opt if (q:=table(i)[0].find_nearest(v.tolist()))[0] is not None)
   tree,weights,x,f=table(num);ids=f[hit[2]];tri=x[ids].astype(float)
   A=np.vstack([tri.T,np.ones(3)]);b=np.maximum(0.,np.linalg.lstsq(A,np.r_[np.array(hit[0]),1.],rcond=None)[0]);b/=b.sum()
   w={}
   for m,fac in zip(ids,b):
    for k,y in weights[m].items():w[k]=w.get(k,0.)+y*fac
  maps.append([num,*ids,*b]);s=sum(w.values());assert s>.96
  values.append({k:q/s for k,q in w.items() if q/s>1e-8})
 names=sorted({k for row in values for k in row})
 groups={k:obj.vertex_groups.new(name=k) for k in names}
 cols=max(len(v)for v in values);index=np.zeros((len(points),cols),'i');amount=np.zeros((len(points),cols),'f')
 for r,row in enumerate(values):
  for j,(name,q)in enumerate(sorted(row.items(),key=lambda u:-u[1])):
   g=groups[name];g.add([r],q,'REPLACE');index[r,j]=g.index;amount[r,j]=q
 assert abs(amount.sum(1)-1).max()<2e-6
 mod=obj.modifiers.new('V52.1 · 衣片蒙皮','ARMATURE');mod.object=arm
 charts[panel+'_ids']=index;charts[panel+'_weights']=amount;charts[panel+'_group_names']=np.array(names);charts[panel+'_links']=np.asarray(maps)
 changes[panel]=dict(vertices=len(points),faces=len(obj.data.polygons),max_influences=cols,exact_transfers=direct)
def make(panel,cn,arr,mats):
 p=arr[panel+'_p'];f=arr[panel+'_f'];uv=arr[panel+'_uv'][f].copy()
 m=B.meshes.new('521 · '+cn);m.from_pydata(p.tolist(),[],f.tolist());m.update()
 for mt in mats:m.materials.append(mt)
 if panel=='Dress':
  q=np.ptp(uv[:,:,0],axis=1)>.5;u=uv[:,:,0];u[q[:,None]&(u<.5)]+=1.
  smooth=np.ones(len(f),bool)
 else:
  mat=arr[panel+'_m'];m.polygons.foreach_set('material_index',mat.ravel());smooth=(mat==0)|(mat==2)
  # leave the folded return itself sharp
  smooth[f.min(1)<len(p)//2]=True
  smooth[(f.max(1)>=len(p)//2)&(f.min(1)<len(p)//2)]=False
 m.polygons.foreach_set('use_smooth',smooth)
 layer=m.uv_layers.new(name='Panel');layer.data.foreach_set('uv',uv.astype('f').ravel())
 if panel=='Dress':cutUV(m,p,f)
 obj=B.objects.new('V521_'+panel,m);skin(obj,panel,p);obj['piece']=cn
 return obj
ivory=cloth('雪白 · 柔缎','F2EDEB','A09AAA',.49,.32,True)
charcoal=cloth('炭灰 · 叠裙','372D32','13101C',.68,.22)
edge=cloth('炭灰 · 折边','403439','1B1420',.62,.30)
rev=cloth('墨黑 · 里布','241F27','0F0E1A',.74,.22)
dress=make('Dress','一体露肩连衣裙',white,[ivory]);wg=group('01  白裙  /  立领至裙摆',[dress])
dark=group('02  深色侧叠裙',[make(key,label,outer,[charcoal,edge,rev])for key,label in [('Cascade','垂片'),('Middle','斜褶'),('Turn','翻片')]])
np.savez_compressed(D/'Mapping/skin.npz',**charts)
core=group('00  E2  /  身体、面部与鞋袜',[o for i,o in base.items() if 9<=i<=558 or 959<=i<=966 or i in (972,973)])
helpers=group('00  骨架、控制与灯光',[o for o in sc.objects if o.type not in ('MESH','CAMERA')])
coatmat=quiet(base[940].active_material,'钴蓝外裙');slev=quiet(base[938].active_material,'钴蓝长袖')
bodycoat=replace(940,'Main',outer['coat'],coatmat)
coat=group('03  蓝外衣  /  主裁片与袖口',[bodycoat]+[base[i] for i in (935,936,941,942,943,974)])
access=group('05  星银扣、腰链与领巾',[base[i] for i in (0,1,2,3,4,5,6,7,8,948,949,950,953,955,956,957,969,970)])
star=group('02  侧叠裙  /  银星扣',[base[952]])
tails=group('06  飘带与手部小件',[base[i]for i in base if 559<=i<935])
data={}
for key in ['S1','S2','S3']:
 q=dict(np.load(D/'Shoulder'/(key+'.npz')))
 assert set(k for k in q if not np.array_equal(q[k],p0[k]))=={gam(i) for i in (937,938,939,954,958)}
 c=group('04  '+key+'  /  翻领与双袖',[replace(i,key,q[gam(i)],slev if i!=937 else None)for i in (937,938,939)])
 a=group('05  '+key+'  /  肩扣',[replace(i,key,q[gam(i)])for i in (954,958)])
 data[key]=[c,a]
for key in ('S2','S1','S3','white','side','coat'):
 sel=key if key in data else 'S2'
 s=B.scenes.new(labels[key]);s.world=sc.world;s['variant']=key;s['V52.1']='E2 · 静置服装审阅，未重算动态接触。'
 s.render.fps=24;s.frame_set(1)
 cam=sc.camera.copy();cam.data=cam.data.copy();cam.name='正交 / '+key;s.collection.objects.link(cam);s.camera=cam;camera(s,0)
 cols=[helpers,core,wg]
 if key!='white':cols.extend([dark,star])
 if key not in ['white','side']:cols.extend([coat,data[sel][0]])
 if key in data:cols.extend([data[sel][1],access,tails])
 for col in cols:s.collection.children.link(col)
 s.cycles.device='CPU'
C.window.scene=B.scenes[labels['S2']]
txt=B.texts.new('00  V52.1 · 阅读')
txt.write('在右上角场景列表切换 S1、S2、S3、白裙、深色叠裙、蓝外衣和 V52 对照。\nS2 仅为打开时预览。第 1 帧，F12 查看实际材质。各场景共用 E2 身体和骨架。\n此工程为静置版，未进行动态接触标定。原型由宁嗲我叫那路多制作。')
C.view_layer.update()
for screen in B.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
   space.region_3d.view_location=(0,0,.885);space.region_3d.view_distance=2.38
if dst.exists():assert read(D/'Audit/build.json')['sha256']==sha(dst)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
rec=dict(sha256=sha(dst),source_sha256=sha(src),bind=changes,scenes=labels,inputs={s:sha(D/s)for s in ['Shoulder/S1.npz','Shoulder/S2.npz','Shoulder/S3.npz','Tailor/outer.npz','White/white.npz','Mapping/skin.npz']})
(D/'Audit/build.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),'utf8')
print('READY',changes,flush=True)

