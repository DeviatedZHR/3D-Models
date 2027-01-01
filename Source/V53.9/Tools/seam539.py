"""Keep matched side-panel UV splits coincident BEFORE the existing weld.
The group identities are read from the frozen W1 neutral-position corner map,
not generated from the current pose or from a distance threshold in action.
"""
import bpy, numpy as np
from pathlib import Path
R9=Path(__file__).resolve().parents[1]
def apply(sc,oo,src):
 from case537 import activate
 activate(sc,0)
 o=oo['0940']
 data=np.load(R9.parent/'V53.8/Temp/W1_coat.npz')
 p=data['p'];assert len(o.data.vertices)==p.shape[1]
 _,ids=np.unique(p[0],axis=0,return_inverse=True);ids=ids.ravel().astype('i')
 _seam(o,ids,'身侧')
 from case537 import indexed
 # One split edge on the right upper sleeve is already open in neutral.
 # It is an isolated four-edge hole, with opposite vertices forming
 # the two separate lips. Close only these homologous lips.
 o=oo['0939']
 p,t,m=indexed(o,bpy.context.evaluated_depsgraph_get())
 assert m.max()+1==1089
 idx=np.arange(len(p),dtype='i')
 lip=np.isin(m,[255,261])
 assert np.max(np.linalg.norm(p[lip]-p[lip][0],axis=1))<1.5
 idx[lip]=np.flatnonzero(lip)[0]
 _seam(o,idx,'袖侧')
def _seam(o,ids,label):
 # A single accumulated position is shared by every vertex within a group.
 # Point attributes, loop normals and UVs are retained.
 attr=o.data.attributes.new('seam539_group','INT','POINT')
 attr.data.foreach_set('value',ids)
 o.data.update()
 before=next(i for i,m in enumerate(o.modifiers)if m.type=='WELD')
 mod=o.modifiers.new('V53.9 · '+label+'同位','NODES')
 group=mod.node_group=bpy.data.node_groups.new('V53.9 · 成组约束衣片接缝','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,x,y):
  n=group.nodes.new(t);n.location=(x,y);return n
 link=group.links.new
 m=node('GeometryNodeInputNamedAttribute',-740,-220);m.data_type='INT';m.inputs['Name'].default_value=attr.name
 pos=node('GeometryNodeInputPosition',-740,10)
 def summ(dt,y):
  n=node('GeometryNodeAccumulateField',-440,y);n.data_type=dt;n.domain='POINT';link(m.outputs['Attribute'],n.inputs['Group ID'])
  if dt=='FLOAT':n.inputs['Value'].default_value=1.
  else:link(pos.outputs['Position'],n.inputs['Value'])
  return n.outputs['Total']
 rec=node('ShaderNodeMath',-200,-230);rec.operation='DIVIDE';rec.inputs[0].default_value=1.;link(summ('FLOAT',-240),rec.inputs[1])
 avg=node('ShaderNodeVectorMath',15,10);avg.operation='SCALE';link(summ('FLOAT_VECTOR',80),avg.inputs[0]);link(rec.outputs[0],avg.inputs['Scale'])
 s=node('GeometryNodeSetPosition',210,200)
 link(node('NodeGroupInput',-50,230).outputs[0],s.inputs[0]);link(avg.outputs[0],s.inputs['Position']);link(s.outputs[0],node('NodeGroupOutput',430,200).inputs[0])
 o.modifiers.move(len(o.modifiers)-1,before)
 bpy.context.view_layer.update()

def ray_test(sc,oo):
 """Return 1-pixel-centre visibility tests on the original 848x654 orthographic crop.
 Count directly visible body samples only, respecting intended shoulder opening.
 """
 from case537 import activate,geom,tree
 out=[]
 for f in (35,37):
  activate(sc,f);dg=bpy.context.evaluated_depsgraph_get()
  skin=tree(*geom(oo['0972'],dg))
  p=[];t=[];offset=0
  for n in ['Dress','0958','0938','0939','0937','0940','0943','0953']:
   a,b=geom(oo[n],dg);p.append(a);t.append(b+offset);offset+=len(a)
  shell=tree(np.vstack(p),np.vstack(t))
  for angle,roi in [(39,[602,666,206,270]),(-39,[182,246,206,270]),(-72,[228,259,79,145]),(72,[589,620,79,145])]:
   D=np.deg2rad(angle);rad=np.array([np.sin(D),-np.cos(D),0.]);right=np.array([np.cos(D),np.sin(D),0]);down=np.array([0.,0.,-1.])
   x0,x1,y0,y1=roi
   X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
   xyz=(np.outer(X.ravel()-424,right)+np.outer(Y.ravel()-327,down))*770/848+np.array([0,-60,1270])+rad*1000.
   hits=0
   direction=(-rad).tolist()
   for origin in xyz.tolist():
    s=skin.ray_cast(origin,direction)[3];h=shell.ray_cast(origin,direction)[3]
    if s is not None and (h is None or h>s):hits+=1
   out.append([f,angle,roi,hits])
 return out

