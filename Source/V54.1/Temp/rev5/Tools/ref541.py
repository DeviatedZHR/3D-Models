from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import prep
s,o=load541();prep(s)
for x in list(s.objects):
 if x.type not in ('CAMERA','LIGHT'):x.hide_render=True
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for b in sys.argv[sys.argv.index('--')+1:]:
 if b not in ('D','X'):continue
 a=np.load(ROOT541.parent/'V53.10/Temp'/('pose'+b+'.npz'));p=a['v'];t=a['f'];c=a['colors'];assert len(p)==172 and c.shape==(len(p[0]),3)
 me=B.meshes.new('RefMesh');me.from_pydata((p[171]/1e3).tolist(),[],t.tolist());me.update()
 obj=B.objects.new('Ref',me);s.collection.objects.link(obj)
 ca=me.color_attributes.new(name='ref',type='FLOAT_COLOR',domain='POINT')
 colors=np.concatenate([np.power(c/255.,2.2),np.ones((len(c),1))],axis=1).astype('f')
 ca.data.foreach_set('color',colors.ravel());me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
 mat=B.materials.new('Reference');mat.use_nodes=True
 nt=mat.node_tree;ds=nt.nodes.get('Principled BSDF');ds.inputs['Roughness'].default_value=.62
 node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='ref'
 nt.links.new(node.outputs[0],ds.inputs['Base Color']);nt.links.new(node.outputs[0],ds.inputs['Emission Color']);ds.inputs['Emission Strength'].default_value=.25
 me.materials.append(mat)
 for j in range(0,360,45):
  shot(s,ROOT541/'Review'/f'{b}-v{j}.webp',171,j,(0,11,895),1860,(770,1200),10,0)
 for f in [37,130,160,171]+[i for i in range(172)if i not in (171,37,130,160)]:
  file=ROOT541/'Review'/f'{b}-m{f}.webp'
  if file.exists():continue
  me.vertices.foreach_set('co',(p[f]*.001).astype('f').ravel());me.update();obj.update_tag()
  shot(s,file,f,30,(0,20,961),2070,(432,660),4,3)
 obj.hide_render=True
