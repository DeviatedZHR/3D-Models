"""Freestanding upholstered footstool modelled for the seated contact test. In metres."""
def make_stool():
 col=bpy.data.collections.new('P1 · 道具 / 矮凳');s.collection.children.link(col)
 root=bpy.data.objects.new('P1 · 坐垫中心',None);col.objects.link(root)
 root.empty_display_type='PLAIN_AXES';root.empty_display_size=.05;root.location=(0,.354,0)
 def mat(label,rgb,metal=.0,rough=.53):
  m=bpy.data.materials.new('P1 · '+label);m.diffuse_color=(*rgb,1.);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1.)
  p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
  p.inputs['Emission Color'].default_value=(*rgb,1.);p.inputs['Emission Strength'].default_value=.19 if metal<.4 else .10
  return m
 textile=mat('暮蓝织物',(.054,.083,.155));band=mat('蓝灰滚边',(.148,.19,.284))
 brass=mat('浅金拉丝',(.48,.29,.128),.67,.29);ebony=mat('靛黑木',(.024,.027,.052),.13,.43)
 def piece(label,profile,material,power=4,shift=None,N=80):
  verts=[];polys=[]
  for j,(z,w,d) in enumerate(profile):
   ox,oy=shift(z) if shift else (0,0)
   for i in range(N):
    a=i*2*pi/N;x,y=cos(a),sin(a)
    h=(abs(x)**power+abs(y)**power)**(-1/power)
    verts.append((ox+w*x*h,oy+d*y*h,z))
    k=(i+1)%N
    if j:polys.append(((j-1)*N+i,(j-1)*N+k,j*N+k,j*N+i))
  polys.extend([tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))])
  mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],polys);mesh.update();mesh.materials.append(material)
  for p in mesh.polygons:p.use_smooth=p.index<len(polys)-2
  o=bpy.data.objects.new('P1 · '+label,mesh);col.objects.link(o);o.parent=root
  return o
 pad=piece('坐垫',[(.439,.20,.128),(.440,.215,.139),(.448,.221,.144),(.465,.224,.146),(.49,.224,.146),(.500,.222,.144),(.509,.213,.138),(.514,.20,.127),(.51485,.184,.115),(.51485,.165,.101)],textile)
 piece('滚边',[(.466,.223,.145),(.467,.225,.147),(.4685,.2255,.1475),(.470,.225,.147),(.471,.223,.145)],band)
 piece('底托',[(.401,.189,.115),(.402,.198,.125),(.408,.201,.128),(.429,.206,.132),(.437,.209,.135),(.442,.207,.133)],ebony)
 piece('嵌金细带',[(.429,.205,.131),(.430,.207,.133),(.434,.2084,.1344),(.435,.207,.133)],brass)
 for i,(a,b) in enumerate([(-1,-1),(-1,1),(1,1),(1,-1)]):
  def xy(z):return (a*(.194-.077*z),b*(.127-.069*z))
  def leg(name,t,m):piece(name+str(i+1),[(z,r,r) for z,r in t],m,2.65,xy,24)
  leg('锥脚',[(.024,.012),(.09,.013),(.38,.020),(.415,.022)],ebony)
  leg('脚套',[(0,.010),(.0015,.012),(.028,.0129),(.030,.012)],brass)
  leg('脚环',[(.371,.0199),(.372,.0209),(.38,.021),(.381,.02)],brass)
 root.scale=(0.,)*3;root.keyframe_insert(data_path='scale',frame=534)
 root.scale=(1.,)*3;root.keyframe_insert(data_path='scale',frame=535);root.animation_data.action.name='P1 · 道具入场'
 root['contact_top_m']=.51485
 return pad
pad=make_stool()
