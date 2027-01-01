import bpy,math,bmesh
def apply(s):
 c=bpy.data.collections.new('38 · 动作测试道具');s.collection.children.link(c)
 def tone(n,col,met):
  m=bpy.data.materials.new('38 · '+n);m.use_nodes=True
  sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*col,1.);sh.inputs['Roughness'].default_value=.61;sh.inputs['Metallic'].default_value=met
  sh.inputs['Emission Color'].default_value=(*col,1.);sh.inputs['Emission Strength'].default_value=.34
  return m
 top=tone('靛灰软包',(.071,.119,.191),.03);metal=tone('烟银',(.23,.315,.39),.72);dark=tone('深蓝支座',(.044,.057,.107),.26)
 def item(n,x,y,z,w,dep,h,b,mat):
  a=bpy.data.meshes.new(n);ob=bpy.data.objects.new('38 · '+n,a);c.objects.link(ob)
  mesh=bmesh.new();bmesh.ops.create_cube(mesh,size=1)
  for u in mesh.verts:u.co.x*=w;u.co.y*=dep;u.co.z*=h
  mesh.to_mesh(a);mesh.free();ob.location=(x,y,z)
  md=ob.modifiers.new('圆角','BEVEL');md.width=b;md.segments=5;md.harden_normals=True
  a.materials.append(mat);return ob
 item('座垫',0,.343,.437,.337,.273,.054,.021,top)
 item('支座',0,.343,.402,.309,.241,.021,.008,dark)
 item('银边',0,.343,.413,.313,.248,.004,.0018,metal)
 for side in (-1,1):
  for ds in (-1,1):
   item('椅腿',.130*side,.343+.10*ds,.201,.031,.031,.398,.006,dark)
   item('脚套',.130*side,.343+.10*ds,.016,.0315,.0315,.032,.004,metal)
 return 'seat top Z = .464 m'
