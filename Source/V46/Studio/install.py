"""Install a true skinned lining and rebuild only two post-skin layers on a V45 file."""
import sys, pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from assemble import *
def lining(scene,game):
 a=scene.objects['Keystone' if game else 'RIG_FEMEND']
 body=np.load(root/'Body/support.npz');v=body['pos'];f=body['faces']
 m=bpy.data.meshes.new('46 · 连续躯干和袖内支撑')
 m.from_pydata(v.tolist(),[],f.tolist());m.update()
 assert not m.validate()
 o=bpy.data.objects.new('Game_0971' if game else '46 · 靛蓝贴身内衬',m)
 scene.collection.objects.link(o)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 m.attributes.new('region','INT','POINT').data.foreach_set('value',body['region'].astype('i'))
 for i in np.unique(body['ids']):
  z=np.where(body['ids']==i,body['weights'],0).sum(1)
  if z.max()<=0.:continue
  name=rig[int(i)]['name'];assert name in a.data.bones,name
  g=o.vertex_groups.new(name=name)
  for j in np.flatnonzero(z>0):g.add([int(j)],float(z[j]),'REPLACE')
 mod=o.modifiers.new('46 · 体表蒙皮','ARMATURE');mod.object=a
 mat=bpy.data.materials.new('46 · 深靛弹力内衬');mat.use_nodes=True
 c=[((x/255+.055)/1.055)**2.4 for x in [35,53,79]]+[1.]
 mat.diffuse_color=c
 bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.88
 bs.inputs['Specular IOR Level'].default_value=.19
 m.materials.append(mat)
 o['功能']='贴身深蓝布料与袖内支撑。碰撞使用米制体表稀疏采样，几何本身为服饰。'
 o['support_hash']=hashlib.sha256((root/'Body/support.npz').read_bytes()).hexdigest()
 return dict(name=o.name,n=len(v),triangles=len(f),bone_groups=len(o.vertex_groups),hash=o['support_hash'])
def prep():
 n=sum(c['frames'] for c in clips)
 store=root/'Scratch';store.mkdir(exist_ok=True)
 for tag in ['pose','collision']:
  data={}
  row=0
  for c in clips:
   for key,rows,col,d in unpack(root/'Site/assets/lab'/(c['id']+'-'+tag+'.gz')):
    js=cols[key][col]
    if key not in data:
     size=json.loads((p/'build_game.json').read_bytes())['layers']['collision'][key]['n_vertices']
     data[key]=np.zeros((n,size,3),'f')
    data[key][np.ix_(np.asarray(rows)+row,js)]=d.astype('f')*.00001
   row+=c['frames']
  assert row==n
  np.savez(store/(tag+'.npz'),**data)
def install(game):
 role='游戏运行版' if game else '制作母版';short='game' if game else 'master'
 src=next((root.parent/'V45').glob('*'+role+'.blend'))
 dest=root/src.name.replace('V45','V46')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 frames=np.concatenate([np.arange(a,a+c['frames'])for a,c in zip(spans(),clips)])
 ctrl=s.objects['V45 · 通用形变'];ctrl.name=pack.CONTROL
 obj=lambda n:s.objects[n if game else names[n]]
 receipt={'edition':role,'v45':hashlib.sha256(src.read_bytes()).hexdigest(),'layers':{},'lining':lining(s,game)}
 for k in names:
  o=obj(k)
  for mod in list(o.modifiers):
   if mod.name.startswith(('45 · 01','45 · 02')):
    group=mod.node_group
    o.modifiers.remove(mod)
    if group.users==0:bpy.data.node_groups.remove(group)
  for tag in ['c4501','c4502']:
   a=o.data.attributes.get(tag)
   if a:o.data.attributes.remove(a)
 for layer,tag in [('pose',pack.GT),('collision',pack.GS)]:
  cache=np.load(root/'Scratch'/(layer+'.npz'));info=receipt['layers'][layer]={}
  for k in cache:
   info[k]=pack.apply(obj(k),ctrl,tag,k,frames,cache[k])
   print(role,layer,k,info[k].get('num_vectors',0),flush=True)
  cache.close()
 s['KeystoneVersion']='46';s['GeneralMotion']='V46 / lining, seated drape, constrained membrane / 24 fps'
 s.frame_set(2180);s.use_preview_range=True;s.frame_preview_start=2117;s.frame_preview_end=2241
 for f in [16,64,107,117,125]:s.timeline_markers.new('46 · F%03d'%f,frame=2116+f)
 txt=bpy.data.texts.new('00 · V46 使用说明')
 txt.write('基石少女 V46   /   '+role+'\n\n打开停在矮凳坐起 F064。预览 2117–2241。选中「V46 · 通用形变」，调节 01 姿态和 02 接触。制作母版保留 00 运行版蒙皮对齐。\n新增内衬为独立连续蒙皮网格，保留原安全裤与衣物。缓存仅供相应九条动作。请到网页验证页对照 V45，其他动作需要重新求解。\n\n'+'\n'.join(f"{a}–{a+c['frames']-1}　{c['label']}" for a,c in zip(spans(),clips)))
 bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 receipt['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 (p/('install_'+short+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else ['prepare','game','master']
 if 'prepare'in args:prep()
 for mode in ('game','master'):
  if mode in args:install(mode=='game')


