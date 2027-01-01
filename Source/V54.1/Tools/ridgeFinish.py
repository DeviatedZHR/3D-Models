from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
def apply(s,o):
 import bpy
 from shell14 import Graph
 m=o['0937']
 assert s.get('trial')=='B1' and len(m.data.vertices)==1195
 if m.data.users>1:m.data=m.data.copy()
 me=m.data
 arr=np.load(Path(__file__).with_suffix('.npz'))
 ix=arr['ix'];z=arr['delta']
 a=me.attributes.new('KS541_crest','FLOAT_VECTOR','POINT')
 a.data.foreach_set('vector',(z[ix]*.001).astype('f').ravel())
 g=Graph('V54.1 · 翻领折脊')
 g.end(m,g.attr('KS541_crest',-4,3,'FLOAT_VECTOR'),True)
 paths=[[90,91,93,95,159,164,168,171,175],[352,353,354,356,359,247,246,248],[87,89,92,97,163,166,172,176,180],[349,350,288,286,254,252,251,250]]
 edges={tuple(sorted(e))for t in paths for e in zip(t,t[1:])}
 for e in me.edges:
  if tuple(sorted(ix[list(e.vertices)])) in edges:e.use_edge_sharp=True
 # Define a local crease mask; keep the base color/normal texture and the original shader elsewhere.
 mask=np.zeros(1056,'f')
 mask[[90,91,93,95,159,164,168,171]]=[.28,.75,1,1,1,1,.91,.45]
 mask[[351,353,354,356,359,247,246]]=[.12,.58,.96,1,1,1,.36]
 mask[[162,160,155,154,156,167,169]]=[.07,.10,.15,.15,.10,.10,.05]
 mask[[355,357,358,360,240,239,242]]=[.05,.1,.17,.15,.16,.04,.1]
 mask[[89,92,97,163,166,172,176]]=[.15,.38,.55,.57,.57,.47,.12]
 mask[[350,288,286,254,252,251]]=[.15,.36,.55,.57,.57,.26]
 a=me.attributes.new('KS541_creaseMask','FLOAT','POINT');a.data.foreach_set('value',mask[ix])
 mtl=me.materials[0].copy();me.materials[0]=mtl
 tree=mtl.node_tree;N=tree.nodes;link=tree.links.new
 node=N['Mix (Legacy).009']
 old=node.inputs[0].links[0].from_socket
 def add(n,l,x,y):
  a=N.new('ShaderNode'+n);a.name=a.label=l;a.location=(node.location.x+x,node.location.y+y);return a
 at=add('Attribute','外脊范围',-860,-610);at.attribute_name=a.name
 md=add('Math','保留折面明暗',-620,-610);md.operation='MULTIPLY';md.inputs[1].default_value=-.65;link(at.outputs['Fac'],md.inputs[0])
 ad=add('Math','保留丝缎色',-430,-610);ad.operation='ADD';ad.inputs[1].default_value=1.;link(md.outputs[0],ad.inputs[0])
 mu=add('Math','翻折明暗',-220,-610);mu.operation='MULTIPLY';link(old,mu.inputs[0]);link(ad.outputs[0],mu.inputs[1]);link(mu.outputs[0],node.inputs[0])
 # Narrow the existing compensating highlight within this region only.
 w=add('Math','折线收窄',-610,-840);w.operation='MULTIPLY';w.inputs[1].default_value=-2.1;link(at.outputs['Fac'],w.inputs[0])
 v=add('Math','脊边亮带',-380,-840);v.operation='ADD';v.inputs[1].default_value=3.15;link(w.outputs[0],v.inputs[0]);link(v.outputs[0],N['Map Range.008'].inputs[2])
 # Two actual fold planes. A corner attribute follows the crease without smoothing across the main bevel.
 rows=set(sum(paths,[]));inn={162,160,155,154,156,167,169,355,357,358,360,240,239,242,852,352}
 creases=set(sum(paths[:2],[]));outer=set(sum(paths[2:],[]))
 shade=np.zeros(len(me.loops),'f')
 for poly in me.polygons:
  ids=ix[list(poly.vertices)];band=set(ids)
  if not band.intersection(rows):continue
  center=band.issubset(rows) and bool(band & creases) and bool(band & outer)
  for i,j in zip(poly.loop_indices,ids):
   if j in creases:shade[i]=mask[j]*(.13 if center else -.215)
   elif j in outer:shade[i]=min(1.,mask[j]*1.85)*(.035 if center else -.185)
   elif j in inn:shade[i]=-mask[j]*.65
 a=me.attributes.new('KS541_ridge_illuminance','FLOAT','CORNER');a.data.foreach_set('value',shade)
 shell=add('Attribute','折脊分面',200,-700);shell.attribute_name=a.name
 scale=add('Math','折面响应',430,-700);scale.operation='ADD';link(shell.outputs['Fac'],scale.inputs[0]);scale.inputs[1].default_value=1.
 vm=add('VectorMath','保留藏蓝基色',640,-590);vm.operation='SCALE';link(scale.outputs[0],vm.inputs['Scale'])
 src=N['Mix (Legacy).010'].outputs[0];to=[l.to_socket for l in src.links]
 link(src,vm.inputs[0])
 for sk in to:link(vm.outputs[0],sk)
 me.update();m.update_tag();bpy.context.view_layer.update()

