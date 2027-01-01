import bpy,numpy as np,json,sys,hashlib,shutil,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'V53.16/Tools'))
import b16
from studio535 import shot,engine
out=root/'Blender/基石少女-V54-A1-双面料首样.blend'
src=b16.p16
def load(path,tag):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 sc=next(s for s in bpy.data.scenes if s.get('trial')==tag)
 b16.activate(sc,171)
 return sc,b16.ids(sc)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def create(obj,k):
 name='Pearl' if k=='Dress' else 'Indigo';satin=k=='Dress'
 if obj.data.users>1:obj.data=obj.data.copy()
 me=obj.data;orig=me.uv_layers.active_index;ren=next(x.name for x in me.uv_layers if x.active_render)
 uv=me.uv_layers.new(name='KS_Textile54',do_init=False)
 a=np.load(root/'Temp'/f'{k}_atlas.npy');assert len(a)==len(me.loops)
 uv.data.foreach_set('uv',a.astype('f').ravel());me.uv_layers[ren].active_render=True;me.uv_layers.active_index=orig;me.update()
 mat=me.materials[0].copy();mat.name='V54 / '+('月白 · 八枚缎' if satin else '深蓝 · 人字斜纹');me.materials[0]=mat
 tree=mat.node_tree;N=tree.nodes;link=tree.links.new
 spec=next(n for n in N if n.type=='BSDF_PRINCIPLED')
 emi=next(n for n in N if n.type=='EMISSION')
 bump=next(n for n in N if n.type=='BUMP')
 origin=spec.location.copy()
 fr=N.new('NodeFrame');fr.label='V54 · '+name+' / KS_Textile54';fr.location=(origin.x-2200,origin.y-1800)
 def node(kind,label,x,y):
  n=N.new('ShaderNode'+kind);n.label=n.name=label;n.parent=fr;n.location=(x,y);return n
 def feed(sock,v):
  if isinstance(v,(float,int)):sock.default_value=v
  else:link(v,sock)
 def scalar(op,label,v,w,x,y):
  a=node('Math',label,x,y);a.operation=op;feed(a.inputs[0],v);feed(a.inputs[1],w);return a.outputs[0]
 control=node('Value','V54 · 面料强度 0–1',0,300);control.outputs[0].default_value=1.0
 uvn=node('UVMap','独立裁片 UV',0,0);uvn.uv_map='KS_Textile54'
 tile=node('VectorMath','物理密度 · 64 根纱线',230,30);tile.operation='SCALE';link(uvn.outputs[0],tile.inputs[0])
 pp=json.loads((root/'Audit/packing.json').read_text())[k]['pixel_per_mm']
 tile.inputs['Scale'].default_value=2048/pp/(50 if satin else 67)
 def tex(role,x,y,repeat):
  im=bpy.data.images.load(str(root/'Textures'/(name+'_'+role+'.png')),check_existing=False)
  im.colorspace_settings.name='Non-Color';im.pack()
  n=node('TexImage',name+' · '+role,x,y);n.image=im;n.extension='REPEAT'if repeat else 'EXTEND'
  link(tile.outputs[0] if repeat else uvn.outputs[0],n.inputs[0]);return n.outputs[0]
 base=tex('Yarn',460,0,True);normal=tex('NormalGL',460,390,True);mask=tex('Tailor',460,-345,False)
 sep=node('SeparateColor','明度 / 粗糙度 / 经纬',760,0);link(base,sep.inputs[0])
 zone=node('SeparateColor','上身 / 下摆 / 腰带',760,-360);link(mask,zone.inputs[0])
 # The three garment channels temper response at the waist and pick up a satin edge near the hem.
 a=scalar('MULTIPLY','上片',zone.outputs[0],.12,970,-300)
 h=scalar('MULTIPLY','摆缘',zone.outputs[1],.25,970,-500)
 w=scalar('MULTIPLY','腰部',zone.outputs[2],-.14,970,-700)
 g=scalar('ADD','局部响应',scalar('ADD','片区合成',a,h,1180,-330),w,1390,-420)
 g=scalar('ADD','布纹底量',g,.82,1600,-420)
 amt=scalar('MULTIPLY','面料混合',g,control.outputs[0],1810,-300)
 value=scalar('SUBTRACT','纱线起伏',sep.outputs[0],.5,980,-10)
 axis=scalar('SUBTRACT','经纬对比',sep.outputs[2],.5,1180,160)
 axis=scalar('MULTIPLY','浮线明度',axis,.24,1400,150)
 value=scalar('ADD','线迹',value,axis,1600,120)
 value=scalar('MULTIPLY','布纹显色',value,.23 if satin else .31,1820,120)
 value=scalar('ADD','保持底色',value,1.,2030,120)
 for j,(node0,sock) in enumerate(((spec,'Base Color'),(emi,'Color'))):
  src0=node0.inputs[sock].links[0].from_socket
  n=node('MixRGB','保留原色 '+str(j+1),2250,100-j*250);n.blend_type='MULTIPLY'
  link(amt,n.inputs[0]);link(src0,n.inputs[1]);link(value,n.inputs[2]);link(n.outputs[0],node0.inputs[sock])
 r=spec.inputs['Roughness'].default_value
 rough=scalar('SUBTRACT','粗糙度差量',sep.outputs[1],r,1180,-80)
 rough=scalar('MULTIPLY','粗糙度混合',rough,amt,2030,-500)
 rough=scalar('ADD','粗糙度',rough,r,2250,-500)
 link(rough,spec.inputs['Roughness'])
 nm=node('NormalMap','织纹切线法线',2240,380);nm.uv_map='KS_Textile54'
 link(normal,nm.inputs['Color']);link(scalar('MULTIPLY','微表面强度',amt,.28 if satin else .40,2000,360),nm.inputs['Strength'])
 link(nm.outputs['Normal'],bump.inputs['Normal'])
 mat['KS_V54']=name
 print(name,pp,len(me.loops),flush=True)
def build():
 digest0=digest(src);a,oo=load(src,'D1');base=a.name
 for s in list(bpy.data.scenes):
  if s!=a:bpy.data.scenes.remove(s)
 a.name='00　D1 · 原材质对照'
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 with tempfile.TemporaryDirectory(dir=root/'Temp')as d:
  src1=Path(d)/'copy.blend';shutil.copyfile(src,src1)
  with bpy.data.libraries.load(str(src1),link=False)as (x,y):y.scenes=[base]
  sc=y.scenes[0]
 sc['trial']='A1';sc.name='01　A1 · 雪白柔缎与深蓝人字纹'
 b16.activate(sc,171);o=b16.ids(sc)
 for k in ('Dress','0940'):
  assert oo[k].data!=o[k].data
  create(o[k],k)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 for lib in list(bpy.data.libraries):
  assert not list(lib.users_id)
  bpy.data.libraries.remove(lib)
 for t in list(bpy.data.texts):
  if '使用说明'in t.name:bpy.data.texts.remove(t)
 t=bpy.data.texts.new('00 · V54 A1 使用说明')
 t.write('00 为 D1 原材质，01 为 A1 双面料首样。请保持同帧切换。白搭和蓝外衣各使用独立 KS_Textile54 坐标，原控制和几何保留。双材质节点中的 V54 · 面料强度 0–1 可独立调节。NormalGL 为正 Y 切线法线，Yarn 的 RGB 为纱线明度、粗糙度、经纬权重，Tailor 的 RGB 为上身、摆缘、腰部。所有面料图均按非颜色数据读取并打包。仅针对白搭与蓝衣主件，尚未修改袖片、面部与发型。')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 assert digest(src)==digest0
 print('SAVED',out,flush=True)
def run():
 if 'render' not in sys.argv:build()
 sc,o=load(out,'A1');ref=next(s for s in bpy.data.scenes if s.get('trial')=='D1')
 data=dict(source=digest(src),candidate=digest(out),maps={})
 for im in bpy.data.images:
  if im.name.startswith(('Pearl','Indigo')):
   assert im.packed_file and im.colorspace_settings.name=='Non-Color'
   assert hashlib.sha256(im.packed_file.data).hexdigest()==digest(root/'Textures'/im.name)
   data['maps'][im.name]=list(im.size)
 assert len(data['maps'])==6
 for k in ('Dress','0940'):
  assert 'KS_Textile54' not in b16.ids(ref)[k].data.uv_layers
  assert all('KS_Textile54'in ob.data.uv_layers for ob in [o[k]])
  assert all(n.image.packed_file for n in o[k].data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
 for f in [171,37,130,145,160,165]:
  vals=[]
  for s in (ref,sc):
   b16.activate(s,f);dg=bpy.context.evaluated_depsgraph_get();objs=b16.ids(s)
   vals.append(np.vstack([b16.geom(objs[k],dg)[0] for k in ['Dress','0940','0972']]))
  data[str(f)]=float(abs(vals[1]-vals[0]).max())
 (root/'Audit/verify.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8');print('readback',data,flush=True)
 if 'norender' in sys.argv:return
 engine()
 for tag,scene in [('D1',ref),('A1',sc)]:
  scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False;scene.render.engine='CYCLES'
  for i,(ang,ctr,L) in enumerate([(27,(0,-25,1188),510),(24,(68,-84,1213),133),(0,(12,-112,1034),106)]):
   shot(scene,root/'Temp'/f'{tag}-{i}.png',171,ang,ctr,L,(840,680),13,0)
if __name__=='__main__':run()
