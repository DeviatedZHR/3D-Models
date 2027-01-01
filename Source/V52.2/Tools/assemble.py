import sys,heapq
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
assert sha(src)=='a746ae566a0fe952ed6e36e2abb1726aa1a7f36ca5f59da1cf0033ee3da93ccb'
openfile(src)
args=sys.argv[sys.argv.index('--')+1:]
draft='draft'in args
s2=next(x for x in B.scenes if x.name.startswith('01 '))
solo=next(x for x in B.scenes if x.name.startswith('04 '))
lookup={int(o.name[-4:]):o for o in s2.objects if o.type=='MESH' and 'Game_' in o.name}
assert len(lookup)==122
top=s2.objects['V521_Dress']
base=dict(np.load(S/'Shoulder/S2.npz'));base['Game_0940']=np.load(S/'Tailor/outer.npz')['coat']
dress0=dict(np.load(S/'White/white.npz'))

record={'blender':bpy.app.version_string,'source':sha(src),'scenes':{},'inputs':{},'art':{}}
def srcdata(folder,k):
 p=D/folder/(k+'.npz')
 record['inputs'][str(p.relative_to(D).as_posix())]=sha(p)
 return dict(np.load(p))
def collection(label,objs):
 c=B.collections.new(label)
 for o in objs:c.objects.link(o)
 return c
def copygeom(src,k,p,ref):
 ob=src.copy();m=ob.data=src.data.copy();ob.name=k+'_'+src.name;m.name=ob.name+' · mesh'
 ob['basis']=src.name;ob['trial']=k
 d=p.astype(float)-ref.astype(float)
 blocks=m.shape_keys.key_blocks if m.shape_keys else []
 for t in blocks:t.data.foreach_set('co',(co(t.data)+d).astype('f').ravel())
 m.vertices.foreach_set('co',co(blocks[0].data).ravel() if blocks else p.astype('f').ravel())
 if m.shape_keys:m.shape_keys.update_tag()
 m.update()
 return ob
def skinshader(ob,k,p):
 m=ob.data
 for nm,v in [('V43_CollarRest',p),('V522_CollarGuide',base[gam(972)])]:
  if nm in m.attributes:m.attributes.remove(m.attributes[nm])
  a=m.attributes.new(nm,'FLOAT_VECTOR','POINT')
  a.data.foreach_set('vector',v.astype('f').ravel())
 ma=m.materials[0].copy();ma.name='V52.2 · 肩颈皮肤 · '+k;m.materials[0]=ma
 t=ma.node_tree;n=t.nodes;ln=t.links.new
 old=next(a for a in n if a.type=='GROUP' and '锁骨' in a.name)
 old.node_tree=old.node_tree.copy();old.node_tree.name='V52.2 · 锁骨曲线 · '+k
 old.name='V52.2 · 锁骨 · '+k
 old.label='按 E2 蒙皮前坐标定位'
 # Anchor the arc independently of joint motion. Rest stores the variant coordinates for further editing.
 for nd in old.node_tree.nodes:
  if nd.type=='ATTRIBUTE':nd.attribute_name='V522_CollarGuide'
  if nd.type!='MATH':continue
  for x in nd.inputs:
   if x.is_linked:continue
   q=x.default_value
   for u,v in [(.042,.0345),(.028,.0289),(1.3622,1.3728),(-.00495,-.0032),(.0049,.0039)]:
    if abs(q-u)<2e-7:x.default_value=v
 for x,v in zip(old.inputs,[.06,.12,.0035,.00265]):x.default_value=v
 end=n['Emission'];mul=n['V43_CollarTint']
 strength=n.new('ShaderNodeMapRange');strength.location=(6780,-350)
 strength.inputs[1].default_value=.89;strength.inputs[2].default_value=1.0
 strength.inputs[3].default_value=.30;strength.inputs[4].default_value=0
 ln(old.outputs[0],strength.inputs[0])
 warm=n.new('ShaderNodeMixRGB');warm.location=(7060,-50);warm.blend_type='MULTIPLY';warm.label='锁骨下沿 · 暖色渐变'
 warm.inputs[2].default_value=(1,.66,.53,1)
 ln(strength.outputs[0],warm.inputs[0]);ln(mul.outputs[0],warm.inputs[1]);ln(warm.outputs[0],end.inputs['Color'])

 m.update()
def gray_mat(name,col):
 a=B.materials.new('V52.2 · '+name);a.use_nodes=True;a.diffuse_color=(*col,1)
 t=a.node_tree;t.nodes.clear()
 df=t.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(*col,1)
 out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(260,0);t.links.new(df.outputs[0],out.inputs[0])
 return a
clays=[gray_mat('量体服 · 雾灰',(.43,.485,.565)),gray_mat('量体服 · 深灰',(.245,.307,.397)),gray_mat('量体服 · 腰线',(.16,.206,.292))]
def mannequin(k,ob):
 o=ob.copy();m=o.data=ob.data.copy();o.name=k+'_Clay';m.name=k+' | 灰模';m.materials.clear()
 for mat in clays:m.materials.append(mat)
 q=np.empty((len(m.polygons),3),'f');m.polygons.foreach_get('center',q.ravel());x,y,z=q.T
 mat=np.zeros(len(q),'i');mat[(z<1.075)&(abs(x)<.25)]=1
 mat[((z>1.072)&(z<1.0863)&(abs(x)<.25))|((z>1.385)&(z<1.40))]=2
 m.polygons.foreach_set('material_index',mat);m.update();return o
def edge_uv(p,f):
 from collections import Counter
 edges=Counter((min(int(a),int(b)),max(int(a),int(b)))for a,b in zip(f.ravel(),np.roll(f,-1,1).ravel()))
 adj=[[]for _ in p];dist=np.full(len(p),100.0);q=[]
 for (a,b),c in edges.items():
  length=np.linalg.norm(p[a]-p[b])
  adj[a].append((b,length));adj[b].append((a,length))
  if c==1 and min(p[a,2],p[b,2])>1.16 and max(p[a,2],p[b,2])<1.396:
   for i in (a,b):
    if dist[i]>0:dist[i]=0;heapq.heappush(q,(0,i))
 while q:
  d,a=heapq.heappop(q)
  if d>dist[a]:continue
  for b,length in adj[a]:
   if dist[b]>d+length:
    dist[b]=d+length;heapq.heappush(q,(dist[b],b))
 return dist
def dress(k):
 a=srcdata('White',k)
 p=a['Dress_p'];f=a['Dress_f'].astype('i');uv=a['Dress_uv'][f].copy()
 assert len(p)==len(top.data.vertices)
 ob=top.copy();ob.name=k+'_Dress';m=ob.data=B.meshes.new(k+' · 挂脖白裙')
 m.from_pydata(p.tolist(),[],f.tolist());m.update()
 assert not m.validate(verbose=False)
 for u,v in zip(ob.vertex_groups,top.vertex_groups):assert u.name==v.name
 skin=np.load(S/'Mapping/skin.npz')
 if len(ob.vertex_groups)==0:
  for nm in skin['Dress_group_names']:ob.vertex_groups.new(name=str(nm))
 assert [q.name for q in ob.vertex_groups]==list(skin['Dress_group_names'])
 for i,(row,w)in enumerate(zip(skin['Dress_ids'],skin['Dress_weights'])):
  for j,weight in zip(row,w):
   if weight>0:ob.vertex_groups[int(j)].add([i],float(weight),'REPLACE')
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 q=np.ptp(uv[:,:,0],axis=1)>.5;u=uv[:,:,0];u[q[:,None]&(u<.5)]+=1.
 layer=m.uv_layers.new(name='Panel');layer.data.foreach_set('uv',uv.astype('f').ravel())
 x,y,z=p.T
 collar=1.381-.008*(2/np.pi)*np.arcsin(np.cos(np.abs(x)*184.))+.007*np.exp(-((x/.017)**2))
 seam=(x-(.073-.12*(1.105-z)))
 q=np.stack([z-collar,seam],1)[f]
 arr=p[f].mean(1)
 q[(arr[:,1]>-.010)|(arr[:,2]<1.334),:,0]=.20
 q[(arr[:,1]>-.084)|(arr[:,2]>1.12)|(arr[:,2]<.777),:,1]=.20
 du=edge_uv(p,f)[f]
 # Keep the scalloped collar and lower fold. Add a narrow stitched facing inside each armhole.
 use=(arr[:,2]>1.195)&(arr[:,2]<1.386)
 q[use,:,1]=(du[use]-.0034)*1.26
 uv=m.uv_layers.new(name='Cut',do_init=False);uv.data.foreach_set('uv',q.astype('f').ravel())
 m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
 m.materials.append(top.data.materials[0]);m.update()
 return ob

forms={}
produced=[]
allsc={}
def register(k,part,cols):
 name=names[k+'-'+part]
 sc=B.scenes.new(name);sc['candidate']=k;sc['layer']=part;sc.world=s2.world
 cc=s2.camera.copy();cc.data=s2.camera.data.copy();cc.name='视图 / '+k+' / '+part;sc.collection.objects.link(cc);sc.camera=cc
 for c in cols:sc.collection.children.link(c)
 sc.render.fps=24;sc.frame_set(1);cam(sc,'0')
 allsc[k+'-'+part]=sc
 record['scenes'][k+'-'+part]=name
 return sc
common=collection('00 · 骨架与照明',[o for o in s2.objects if o.type not in ('CAMERA','MESH')])
head=collection('00 · 面部、发型与鞋',[o for i,o in lookup.items() if 9<=i<=558 or 961<=i<=964])
foot=collection('00 · 白裙共用配件',[o for o in solo.objects if o.type=='MESH' and o!=top and o!=lookup[972] and o.name not in head.objects])
ovals={'S2':{},'F1':{},'F2':{},'F3':{}}
for k in ['S2','F1','F2','F3']:
 p=base[gam(972)] if k=='S2' else srcdata('Body',k)[gam(972)]
 body=lookup[972] if k=='S2' else copygeom(lookup[972],k,p,base[gam(972)])
 if k!='S2':skinshader(body,k,p)
 forms[k]=body
 man=mannequin(k,body)
 register(k,'gray',[common,head,collection(k+' · 灰模',[man])])
 if k!='S2' and 'gray'in args:continue
 dr=top if k=='S2' else dress(k)
 core=collection(k+' · 身体',[body])
 dresscol=collection(k+' · 白色连衣裙',[dr])
 register(k,'dress',[common,head,foot,core,dresscol])
 if k!='S2' and 'dress'in args:continue
 trial={}if k=='S2'else srcdata('Shoulder',k)
 changed={}
 for nick,v in trial.items():
  if not nick.startswith('Game_'):continue
  if np.array_equal(v,base[nick]):continue
  i=int(nick[-4:]);assert i not in (972,975,944,945,946,947,951)
  assert i in lookup and v.shape==base[nick].shape
  changed[i]=copygeom(lookup[i],k,v,base[nick]);ovals[k][str(i)]=changed[i].name
 # Give every candidate independent live seam targets and disable obsolete displacement samples.
 linked=0
 for no,ob in changed.items():
  for md in ob.modifiers:
   if md.type!='NODES':continue
   if md.name.startswith('44'):
    md.show_render=False;md.show_viewport=False;continue
   if not md.name.startswith('50'):continue
   md.node_group=md.node_group.copy();md.node_group.name=k+' · '+md.node_group.name
   for node in md.node_group.nodes:
    for inp in node.inputs:
     if inp.type=='OBJECT' and inp.default_value and 'Game_' in inp.default_value.name:
      j=int(inp.default_value.name[-4:]);inp.default_value=changed[j];linked+=1
 if k!='S2':assert linked==8,(k,linked)
 row=[common,head,foot,core,dresscol]
 for col in s2.collection.children:
  objs=[]
  for ob in col.objects:
   if ob.type!='MESH' or ob==top or ob==lookup[972] or ob.name in head.objects or ob.name in foot.objects:continue
   name=ob.name;no=int(name[-4:]) if 'Game_'in name else -1
   objs.append(changed.get(no,ob))
  if objs:row.append(collection(k+' · '+col.name.split('  ',1)[-1],objs))
 full=register(k,'coat',row)
 assert len([o for o in full.objects if o.type=='MESH'])==126
 record['art'][k]={'body':body.name,'dress':dr.name,'coat':ovals[k]}
C.window.scene=allsc.get('F2-coat',allsc['F2-gray'])
for sc in list(B.scenes):
 if sc not in allsc.values():B.scenes.remove(sc)
for scr in B.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
   space.region_3d.view_location=(0,0,.91);space.region_3d.view_distance=2.40
tx=B.texts.new('00 · V52.2 阅读说明')
tx.write('右上角切换场景。01–04 全装，05–08 白裙，09–12 灰模。每组顺序为 F2、F1、F3、V52.1 S2。F2 仅为默认预览。灰模是原身体表面不透明量体配色。第 1 帧静置造型，F12 可查看材质。各场景共用部分对象，独立修改请先复制数据。原型 · 宁嗲我叫那路多。')
C.view_layer.update()
file=D/'Temp/stage.blend' if draft else dst
if file.exists() and not draft:
 previous=read(D/'Audit/build.json')
 assert sha(file)==previous['sha256'] and previous['inputs']==record['inputs']
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
record['sha256']=sha(file)
savejson(D/('Temp/stage.json' if draft else 'Audit/build.json'),record)
print('READY',len(B.scenes),record['sha256'],flush=True)

