import bpy,bmesh,math,numpy as np,json,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from pathlib import Path
v=Path(__file__).resolve().parent
def cloth(name,base):
 m=bpy.data.materials.new('35 · 安全裤 / '+name)
 m.use_nodes=True;m.diffuse_color=(*base,1)
 t=m.node_tree;t.nodes.clear()
 def node(name,x,y):
  c=t.nodes.new(name);c.location=(x,y);return c
 N=node('ShaderNodeNewGeometry',-800,120)
 L=node('ShaderNodeGroup',-800,360);L.node_tree=bpy.data.node_groups['34 · 光照方向']
 dot=node('ShaderNodeVectorMath',-550,260);dot.operation='DOT_PRODUCT'
 t.links.new(N.outputs['Normal'],dot.inputs[0]);t.links.new(L.outputs[0],dot.inputs[1])
 r=node('ShaderNodeMapRange',-305,233);r.interpolation_type='SMOOTHSTEP';r.clamp=True
 for i,u in enumerate([-.28,.32,.36,.83],1):r.inputs[i].default_value=u
 t.links.new(dot.outputs[1],r.inputs[0])
 em=node('ShaderNodeEmission',-50,160);em.inputs[0].default_value=(*base,1)
 t.links.new(r.outputs[0],em.inputs[1])
 bs=node('ShaderNodeBsdfPrincipled',-50,-50);bs.inputs['Base Color'].default_value=(*base,1);bs.inputs['Roughness'].default_value=.87;bs.inputs['Specular IOR Level'].default_value=.075
 mix=node('ShaderNodeMixShader',250,150);mix.inputs[0].default_value=.31
 t.links.new(em.outputs[0],mix.inputs[1]);t.links.new(bs.outputs[0],mix.inputs[2])
 t.links.new(mix.outputs[0],node('ShaderNodeOutputMaterial',515,125).inputs[0])
 m.cycles.emission_sampling='NONE';return m
def apply(s):
 legs=s.objects['双腿 · 原始轮廓']
 sub=next(x for x in legs.modifiers if x.type=='SUBSURF');prev=sub.levels;sub.levels=sub.render_levels
 bpy.context.view_layer.update()
 ev=legs.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=ev.data
 P=np.array([ev.matrix_world@pt.co for pt in me.vertices])*1000.
 F=np.array([tuple(f.vertices)for f in me.loop_triangles],int)
 W=np.zeros((len(P),len(legs.vertex_groups)))
 for k,x in enumerate(me.vertices):
  for g in x.groups:W[k,g.group]=g.weight
 sub.levels=prev
 T=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
 # Cut a garment pattern from the posed, subdivided leg surface, keep both inseams joined at the top.
 sel=(P[F,2].max(1)>794)
 mask,faces=np.unique(F[sel],return_inverse=True);faces=faces.reshape(-1,3)
 mesh=bpy.data.meshes.new('35 · 运动内层 / 裁片')
 mesh.from_pydata(P[mask].tolist(),[],faces.tolist());mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update()
 # Three continuous boundary loops. Lower bands follow a shallow upward arc toward the outside.
 for x in bm.verts:
  x.co.z-=3.2*((abs(x.co.x)-76.)/76.)
 for z in [805.,807.,814.,933.]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,z),plane_no=(0,0,1),dist=.00005,clear_inner=z==805.)
 bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS')
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.16)
 bm.normal_update()
 for f in bm.faces:
  z=f.calc_center_median().z
  f.material_index=2 if z<807 else 1 if z<814 or z>933 else 0
  f.smooth=True
 for x in bm.verts:x.co.z+=3.2*((abs(x.co.x)-76.)/76.)
 bm.normal_update()
 # Controlled clearance from skin. Keep the normal field continuous across cut bands.
 NN=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
 for i in range(3):np.add.at(NN,F[:,i],fn)
 NN/=np.maximum(np.linalg.norm(NN,axis=1)[:,None],1e-12)
 for k in range(2):
  A=np.zeros_like(NN)
  for j in range(3):np.add.at(A,F[:,j],NN[F[:,(j+1)%3]]+NN[F[:,(j+2)%3]])
  NN=NN*.7+.3*A/np.maximum(np.linalg.norm(A,axis=1)[:,None],1.e-8);NN/=np.maximum(np.linalg.norm(NN,axis=1)[:,None],1e-12)
 layer=bm.verts.layers.deform.verify()
 for q in bm.verts:
  pos,n,idx,d=T.find_nearest(q.co)
  a,b,c=[Vector(P[j]) for j in F[idx]]
  beta=np.array(barycentric_transform(pos,a,b,c,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))).clip(0,1)
  beta/=beta.sum()
  weights=(beta@W[F[idx]]);weights/=weights.sum()
  for j,w in enumerate(weights):
   if w>1e-7:q[layer][j]=float(w)
  normal=Vector(beta@NN[F[idx]]).normalized()
  q.co=pos+normal*(2.44 if q.co.z<815 or q.co.z>934 else 2.18)
 # Upper waistband extends over the original open torso join.
 ring=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>935]
 assert len(ring)>60
 for dz,shrink in [(4.3,.991),(1.55,.998)]:
  g=bmesh.ops.extrude_edge_only(bm,edges=ring)['geom']
  S=set(x for x in g if isinstance(x,bmesh.types.BMVert))
  ring=[e for e in g if isinstance(e,bmesh.types.BMEdge)and all(x in S for x in e.verts)]
  for x in S:x.co.z+=dz;x.co.x*=shrink;x.co.y*=shrink
  for f in g:
   if isinstance(f,bmesh.types.BMFace):f.material_index=1 if dz>2 else 2;f.smooth=True
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 uv=bm.loops.layers.uv.new('裁片 UV')
 for f in bm.faces:
  front=f.normal.y<0
  for loop in f.loops:
   a=loop.vert.co
   loop[uv].uv=(.5+a.x/340.,(.03 if front else .53)+(a.z-800.)/350.)
 for e in bm.edges:
  if len(e.link_faces)==2:e.seam=(e.link_faces[0].normal.y<0)!=(e.link_faces[1].normal.y<0)
 # Invert linear skinning in the preserved pose so the armature may remain enabled.
 rig=next(x.object for x in legs.modifiers if x.type=='ARMATURE')
 names=[x.name for x in legs.vertex_groups]
 mats=np.array([np.array(rig.matrix_world@rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()@rig.matrix_world.inverted()) for n in names])
 for q in bm.verts:
  w=np.array([q[layer].get(j,0.)for j in range(len(names))])
  assert w.sum()>.998,(q.co,w)
  mat=np.einsum('i,ijk->jk',w/w.sum(),mats)
  q.co=Vector(np.linalg.solve(mat,np.r_[np.array(q.co)*.001,1])[:3])
 bm.to_mesh(mesh);bm.free();mesh.update()
 o=bpy.data.objects.new('35 · 安全裤 · 靛蓝贴身内层',mesh)
 legs.users_collection[0].objects.link(o)
 for n in names:o.vertex_groups.new(name=n)
 for name,color in [('哑光针织',(.014,.023,.072)),('薄包边',(.008,.014,.048)),('压线',(.036,.052,.115))]:
  mesh.materials.append(cloth(name,color))
 ar=o.modifiers.new('随髋与双腿','ARMATURE');ar.object=rig
 so=o.modifiers.new('内层厚度 · 0.62 mm','SOLIDIFY');so.thickness=.00062;so.offset=-1;so.use_rim=True;so.use_even_offset=False;so.material_offset_rim=1
 o['用途']='独立贴身安全裤。按 V34 双腿表面裁片、向外留量，转入现有腿骨权重。保留腰口和裤脚。'
 bpy.context.view_layer.update()
 return dict(name=o.name,vertices=len(mesh.vertices),faces=len(mesh.polygons),materials=[m.name for m in mesh.materials],bones=names,thickness_mm=so.thickness*1000)
def qa(s):
 def ev(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.data;P=np.array([e.matrix_world@x.co for x in me.vertices])*1000
  F=np.array([tuple(f.vertices)for f in me.loop_triangles],int)
  return P,F,BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
 o=next(x for x in s.objects if x.name.startswith('35 · 安全裤'))
 legs=s.objects['双腿 · 原始轮廓']
 sub=next(x for x in legs.modifiers if x.type=='SUBSURF');prev=sub.levels;sub.levels=sub.render_levels;bpy.context.view_layer.update()
 P,F,T=ev(o);L,U,lt=ev(legs)
 selfint=[(i,j)for i,j in T.overlap(T) if i<j and not set(F[i])&set(F[j])]
 hit=T.overlap(lt)
 test=[o for o in s.objects if o.name.startswith(('31 · 侧裙','31 · 钴蓝开襟','31 · 挂颈内裙'))]
 clothhits={}
 for d in test:
  a,b,g=ev(d);clothhits[d.name]=len(g.overlap(T))
 e=np.vstack((F[:,:2],F[:,1:],F[:,[2,0]]));_,n=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 clearance=[lt.find_nearest(x)[3] for x in P if x[2]<944]
 print('base',len(P),len(F),np.sum(n!=2),len(hit),len(selfint),clothhits,'clearance',np.percentile(clearance,[0,5,50,95,100]))
 if hit:print('skin bounds',P[F[[i for i,j in hit]]].mean(1).min(0),P[F[[i for i,j in hit]]].mean(1).max(0))
 if selfint:print('self bounds',P[F[[i for i,j in selfint]]].mean(1).min(0),P[F[[i for i,j in selfint]]].mean(1).max(0))
 # Are all the original upper leg triangles protected? Cast outward along the geometric normal.
 surf=L[U];cen=surf.mean(1);norm=np.cross(surf[:,1]-surf[:,0],surf[:,2]-surf[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1.e-8)
 probes=[T.ray_cast(a,b,12.)[0]!=None for a,b in zip(cen,norm)if 811.5<=a[2]<=945.]
 sub.levels=prev
 print('probe',len(probes),sum(probes))
 return dict(self_pairs=len(selfint),skin_pairs=len(hit),cloth_pairs=clothhits,nonmanifold_edges=int(np.sum(n!=2)),vertices=len(P),triangles=len(F),min_med_max_mm=np.percentile(clearance,[0,50,100]).tolist(),minmax_zmm=[P[:,2].min(),P[:,2].max()],coverage_total=len(probes),coverage_hits=sum(probes))
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(v.parent/'v34/master.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 print(apply(s));print(qa(s))
