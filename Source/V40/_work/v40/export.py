import bpy,numpy as np,sys,json,shutil,time,csv,os
from pathlib import Path
p=Path(__file__).resolve().parent
folder=p/'unity';T=folder/'Textures';T.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(p/('lodR.blend' if sys.argv[-1]=='lod'else 'transferR.blend' if sys.argv[-1]=='transfer'else 'fitR.blend')),load_ui=False,use_scripts=False)
s=bpy.context.scene;rig=s.objects['Keystone'];s.frame_set(1);rig.hide_set(False)
mats={};objects=[o for o in s.objects if o.name.startswith('Game_')]
for o in objects:
 for m in o.data.materials:
  if m:mats.setdefault(m.name,m)
print('model',len(objects),len(mats),flush=True)
u=s.objects['Game_0010'].data;UV=u.uv_layers.active
for k in [0,1,2,10]:
 tex=np.array([UV.data[j].uv[:] for f in u.polygons if f.material_index==k for j in f.loop_indices])
 if len(tex):print('UV',k,tex.min(0),tex.max(0),flush=True)
def export(name,f1=1,f2=1,mesh=True):
 st=time.time();s.frame_start=f1;s.frame_end=f2;s.frame_set(f1 if mesh else 1)
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 if mesh:
  for o in objects:o.hide_set(False);o.select_set(True)
 path=folder/(name+'.fbx')
 r=bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},primary_bone_axis='X',secondary_bone_axis='-Y',use_mesh_modifiers=False,use_triangles=False,use_custom_props=False,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_space_transform=False,add_leaf_bones=False,use_armature_deform_only=False,bake_anim=f2>f1,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0.,path_mode='RELATIVE',embed_textures=False,mesh_smooth_type='OFF',colors_type='SRGB')
 print('FBX',name,r,time.time()-st,path.stat().st_size,flush=True)
clips=dict(Wave=[719,784],Bow=[813,883],Sit=[900,958],Seated=[965,1021],Rise=[1029,1075],Walk=[1092,1246],HoldShuffle=[1301,1397])
if sys.argv[-1]=='transfer':export('HoldCloth',1301,1397,False);sys.exit(0)
if sys.argv[-1]=='clips':
 for n,(f,g) in clips.items():export(n,f,g,False)
 sys.exit()
def interpret(n,m):
 image=next((a.image for a in m.node_tree.nodes if a.type=='TEX_IMAGE' and a.image and a.image.name.startswith('31 ·')),None) if m.node_tree else None
 cloth=n.startswith('34 · 31')
 mat='Cloth';col='294186';metal=0.;rough=.64;alpha=1.;src=''
 if cloth:
  if 'metal' in n or 'hardware' in n:mat='Metal';metal=.80;rough=.28
  elif 'leather' in n:mat='Leather';rough=.34
  elif any(a in n for a in ['silk','linen','ribbon']):mat='Satin';rough=.45
  if image:src=image.name[5:]+'.png'
  col='FFFFFF'
 elif '颏缘' in n:mat='Outline';col='623946';alpha=.012
 elif '虹膜' in n:mat='Iris';col='9681DD'
 elif '巩膜' in n or '眼白'in n:mat='EyeWhite';col='ede5ed'
 elif '肌肤' in n:mat='Face';col='ffe4dd'
 elif '肤色' in n or '颊色' in n:mat='Skin';col='ffe2dc'
 elif '银发'in n or '刘海' in n or '银雾'in n:mat='Hair';col='e9e4ed'if '银雾'not in n else 'afaec9';rough=.39
 elif any(k in n for k in ['眼','睫','眉','浅笑','鼻线','13 ·','折光','V37 ·']):
  mat='Ink';col='443863'
  if '银' in n or '微光'in n or '折光'in n:col='eee8ff'
  elif '浅笑'in n or '鼻线'in n or '下睫'in n:col='935254'
  elif 'Tongue'in n:col='c36874'
  elif 'Palate'in n:col='43172d'
  elif 'enamel'in n.lower():col='fcebe0'
 elif '羽' in n or '刃口' in n:mat='Wing';col='9eacff';alpha=.75 if '薄膜'in n else .98
 elif '银白绣线' in n:mat='Satin';col='ecedff'
 elif '35 ·' in n or '蓝' in n or '深海'in n:col='202854'
 else:mat='Metal';col='cbcbd8';metal=.86;rough=.29
 return [mat,src,col,metal,rough,alpha]
for im in list(bpy.data.images):
 if im.packed_file:
  n=im.name[5:]+'.png'if im.name.startswith('31 · ')else im.name
  (T/n).write_bytes(im.packed_file.data)
for f in (p/'ref').glob('FaceSDF*'):shutil.copyfile(f,T/f.name)
rows=[]
for j,(label,m) in enumerate(sorted(mats.items())):
 mode,img,col,metal,rough,alpha=interpret(label,m);name='K%02d_'%j+mode
 tree=m.node_tree
 m.name=name
 if not tree:m.use_nodes=True;tree=m.node_tree
 tree.nodes.clear();out=tree.nodes.new('ShaderNodeOutputMaterial');a=tree.nodes.new('ShaderNodeBsdfPrincipled');tree.links.new(a.outputs[0],out.inputs[0])
 color=tuple((int(col[t:t+2],16)/255)**2.2 for t in (0,2,4))+(1.,)
 a.inputs['Base Color'].default_value=color;a.inputs['Roughness'].default_value=rough;a.inputs['Metallic'].default_value=metal;a.inputs['Alpha'].default_value=alpha;m.diffuse_color=color
 if mode=='Iris'and label.startswith('34')and(T/'Iris.png').exists():img='Iris.png'
 if mode=='Face' and (T/'FaceNeutral.png').exists():img='FaceNeutral.png'
 if img:
  imgdata=bpy.data.images.load(str(T/img),check_existing=True)
  b=tree.nodes.new('ShaderNodeTexImage');b.image=imgdata;tree.links.new(b.outputs[0],a.inputs['Base Color'])
 rows.append([name,label,mode,img,col,metal,rough,alpha])
if sys.argv[-1]=='lod':
 export('Keystone_LOD1');sys.exit(0)
(folder/'Materials.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
with (folder/'Materials.csv').open('w',encoding='utf-8-sig',newline='')as h:
 w=csv.writer(h);w.writerow(['slot','source','layer','sRGB_RGB','tint_sRGB','metallic','roughness','alpha']);w.writerows(rows)
if sys.argv[-1]=='axis':export('Axis',701,1276);sys.exit(0)
export('Keystone')
export('Full',701,1276)
