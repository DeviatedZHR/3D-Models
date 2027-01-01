"""V52.7 / H0 silver with analytic UVs on the reworked crown, gallery and wings.
Apply to a fresh single-user copy of Metal (V52.6) after its shape is final.
No external image, operator or GPU dependency. Old UVs are kept on the thread arch.
"""
import bpy, math, numpy as np, hashlib, json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
# component, verts per loop, rows, atlas rect (U V width height), mode
# C = closed profile of a band. F = blade. T = tube.
layout=[
(1,160,8,(.015,.693,.970,.103),'C'),
(2,160,15,(.015,.812,.970,.172),'C'),
(3,104,6,(.015,.575,.448,.101),'C'),
(3,64,4,(.476,.575,.125,.101),'C'),
(3,112,8,(.615,.575,.370,.101),'C'),
(4,9,10,(.015,.335,.282,.222),'F'),
(5,9,6,(.312,.447,.159,.110),'F'),
(6,9,13,(.484,.447,.341,.110),'F'),
(7,9,4,(.84,.447,.145,.110),'F'),
(8,80,8,(.015,.188,.376,.133),'C'),
(8,9,5,(.407,.188,.172,.133),'F'),
(9,9,6,(.312,.335,.159,.099),'F'),
(10,9,13,(.484,.335,.341,.099),'F'),
(11,9,4,(.84,.335,.145,.099),'F'),
(12,80,8,(.015,.041,.376,.133),'C'),
(12,9,5,(.407,.041,.172,.133),'F'),
(13,9,10,(.595,.261,.390,.060),'F'),
(14,12,25,(.595,.188,.390,.060),'T')]
# Per-station luma in the linear H0 silver palette, moderated by face tint below.
profiles=[
[.21,.48,.96,.62,.39,.35,.19,.16],
[.18,.26,1.04,.66,.49,.41,.86,.14,.18,.79,1.02,.58,.37,.18,.16],
[.21,.54,.41,.28,.15,.17],[.16,.36,.30,.20,.24,.19],[.18,.26,.88,.72,.22,.51,.16,.16],
[.22,.90,.46,.98,.69,.37,.78,.16,.15],
[.23,.87,.48,1,.71,.30,.68,.17,.14],
[.14,.79,.39,1,.65,.27,.78,.14,.15],
[.17,.72,.46,.93,.49,.37,.71,.18,.18],
[.17,.28,.80,.43,.69,.96,.33,.18],
[.15,.87,.47,.85,.62,.36,.75,.16,.13]]
profiles+=profiles[6:11]+[[.15,.28,.82,1.04,.77,.29,.13,.13,.16],[.54]*12]
def new_shader(source,index):
 name=['V527 Silver · 磨银与亮棱','V527 Blue · 藏蓝衬底','V527 Gold · 浅金挂钩','V527 Inlay · 凹线'][index]
 cached=bpy.data.materials.get(name)
 if cached and cached.get('V527_tech')=='A2':return cached
 ma=source.copy();ma.name=name;ma['V527_tech']='A2'
 nt=ma.node_tree;connect=nt.links.new
 def node(kind,x,y,label):
  n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=label;return n
 uv=node('UVMap',-2140,-870,'展开 / PMX_UV');uv.uv_map='PMX_UV'
 sep=node('SeparateXYZ',-1940,-870,'纵向与槽向');connect(uv.outputs[0],sep.inputs[0])
 def calc(mode,a,b,x,y,title):
  w=node('Math',x,y,title);w.operation=mode
  for k,v in enumerate((a,b)):
   if isinstance(v,(float,int)):w.inputs[k].default_value=v
   else:connect(v,w.inputs[k])
  return w.outputs[0]
 # A broad irregular polishing sweep. No speckle or high frequency scratches.
 p=calc('MULTIPLY',sep.outputs[0],18.82,-1710,-918,'顺纹')
 q=calc('MULTIPLY',sep.outputs[1],9.2,-1710,-1100,'错位')
 a=calc('ADD',p,q,-1510,-883,'弧面流光')
 c=calc('SINE',a,0.,-1320,-883,'长光带')
 gl=calc('MULTIPLY',c,.13 if index==0 else .09,-1120,-883,'明暗变化')
 gl=calc('ADD',gl,.98,-920,-883,'银色基调')
 def mix(a,b,x,y,mode='MULTIPLY',fac=1.):
  t=node('MixRGB',x,y,'银面 / 槽线' if mode=='MULTIPLY' else '切面反射');t.blend_type=mode;t.inputs[0].default_value=fac
  connect(a,t.inputs[1]);connect(b,t.inputs[2]);return t.outputs[0]
 bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 em=next(n for n in nt.nodes if n.type=='EMISSION')
 blend=next(n for n in nt.nodes if n.type=='MIX_SHADER')
 blend.inputs[0].default_value=[.265,.12,.24,.12][index]
 bs.inputs['Metallic'].default_value=[.79,.39,.75,.64][index]
 r=calc('MULTIPLY',c,.045,-1100,-1110,'缎磨方向')
 r=calc('ADD',r,[.273,.37,.235,.39][index],-910,-1110,'反射清晰度')
 connect(r,bs.inputs['Roughness'])
 if index==0:
  # Preserve the original stylized highlights, AO, key light and environment.
  # Replace the old individual atlas swatches with a continuous metal field.
  tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
  prior=[link.to_socket for link in tex.outputs['Color'].links]
  tone=node('Attribute',-915,-500,'冷银折面 / 暖银脊线');tone.attribute_name='V527_Alloy'
  refl=mix(tone.outputs['Color'],gl,-674,-678)
  # UV precision grooves on the main rim and blade. Positions follow the packed strips.
  ramp=node('ValToRGB',-1320,-1445,'外环双槽与内缘银线');connect(sep.outputs[1],ramp.inputs[0])
  table=ramp.color_ramp;table.interpolation='LINEAR'
  table.elements[0].color=(1,1,1,1);table.elements[1].color=(1,1,1,1)
  for y,v in [(2.05,1),(2.38,1.48),(2.71,1),(3.6,1),(3.87,.57),(4.1,1),(5.56,1),(5.91,1.37),(6.09,1),(6.48,.25),(6.91,.19),(7.18,.8),(8.24,.8),(8.83,.46),(9.15,1),(9.47,1.29),(9.8,1),(11.31,1),(11.5,.56),(11.73,1)]:
   pt=table.elements.new(.812+.172*y/15.);pt.color=(v,v,v,1)
  refl=mix(refl,ramp.outputs['Color'],-431,-793)
  # Inset at the split of the crown. U aligns to the crest stations.
  # Other islands in this U range are masked by the crown's V extent.
  cuts=node('ValToRGB',-938,-1450,'星冠暗刻与抛光边')
  cr=cuts.color_ramp;cr.interpolation='LINEAR'
  cr.elements[0].color=(1,1,1,1);cr.elements[1].color=(1,1,1,1)
  for t,bri in [(6.06,1),(6.20,1.4),(6.32,.21),(6.63,.22),(6.74,.92),(6.86,1)]:
   el=cr.elements.new(.015+.282*t/9.);el.color=(bri,bri,bri,1)
  connect(sep.outputs[0],cuts.inputs[0])
  above=calc('GREATER_THAN',sep.outputs[1],.333,-918,-1690,'上冠起点')
  below=calc('LESS_THAN',sep.outputs[1],.563,-918,-1860,'上冠终止')
  gate=calc('MULTIPLY',above,below,-705,-1720,'槽线范围')
  refl=mix(refl,cuts.outputs[0],-211,-925)
  connect(gate,refl.node.inputs[0])
  for a in prior:connect(refl,a)
  nt.nodes.remove(tex)
 else:
  base=em.inputs['Color'].links[0].from_socket;new=mix(base,gl,-670,-808)
  connect(new,em.inputs['Color']);connect(new,bs.inputs['Base Color'])
 return ma

def finish(ob,tag):
 m=ob.data
 assert len(m.vertices)==8060 and len(m.materials)==4 and 'H21_part' in m.attributes
 uv=m.uv_layers['PMX_UV'];coords=np.empty((len(m.loops),2),'f');uv.data.foreach_get('uv',coords.ravel())
 orig=coords.copy()
 arr=np.zeros((len(m.loops),4),'f');arr[:,3]=1.
 specs=[];index=np.zeros(8060,'i')-1
 start=340;cap=0
 for k,(pid,cols,rows,rect,kind)in enumerate(layout):
  index[start:start+cols*rows]=k
  specs.append((pid,cols,rows,rect,kind,start,cap))
  start+=cols*rows;cap+=2*(kind!='C')
 assert start==8060
 parts=m.attributes['H21_part']
 for j in range(4):m.materials.append(new_shader(m.materials[j],j))
 masks=np.zeros(len(m.loops),bool);counts=[0]*15
 # Every side is a UV strip. The two cut edges of each closed strip share normals.
 for f in m.polygons:
  part=parts.data[f.index].value;counts[part]+=1
  if part==0:continue
  f.material_index+=4
  k=index[f.vertices[0]];pid,cols,rows,rect,kind,first,c0=specs[k]
  assert part==pid and all(index[j]==k for j in f.vertices)
  x,y,w,h=rect
  data=[divmod(v-first,cols)for v in f.vertices]
  seam1=any(i==0 for i,j in data) and any(i==rows-1 for i,j in data)
  seam2=any(j==0 for i,j in data) and any(j==cols-1 for i,j in data)
  for l,(i,j) in zip(f.loop_indices,data):
   if len(f.vertices)!=4:
    c=c0+int(i!=0)
    # Caps arranged in a clean patch outside H0 arch bounds.
    u=.610+(c%4)*.033+.0122*math.cos(math.tau*j/cols)
    v=.024+(c//4)*.023+.0096*math.sin(math.tau*j/cols);val=.17
   elif kind=='C':
    a=1. if j==0 and seam2 else j/cols;b=1. if i==0 and seam1 else i/rows
    val=profiles[k][i]
    u=x+w*a;v=y+h*b
   else:
    a=i/(rows-1);b=1. if j==0 and seam2 else j/cols
    u=x+w*a;v=y+h*b
    val=profiles[k][j]*(.83+.21*a+.095*math.cos(3.*math.pi*a))
   # Bright bevels and narrow blade ridges separated by warm and cold cuts.
   if kind=='F' and part!=14 and len(f.vertices)==4:
    seg=min(t[1] for t in data)
    if seam2:seg=8
    if part==13:
     val*=1.17 if seg in (2,3) else .38
    else:
     val*=[.92,.85,1.15,.69,.42,.73,.46,.53,.52][seg]
     if part==4 and i>=7:val*=1.19
     if part==4 and i==6:val*=.55
     if part in (6,10)and i in (3,4):val*=.76
   elif kind=='C':
    val*=.76 if k==1 else .53 if k==4 else .68
    if k in (9,14)and i in (2,3,4):val*=.65
   if val>.66:col=(1.03,.982,.921)
   elif val<.35:col=(.83,.849,.963)
   else:col=(.986,.927,.903)
   arr[l,:3]=[g*val for g in col];coords[l]=(u,v);masks[l]=True
 assert cap==22 and np.allclose(orig[~masks],coords[~masks])
 uv.data.foreach_set('uv',coords.ravel())
 tone=m.color_attributes.new(name='V527_Alloy',type='FLOAT_COLOR',domain='CORNER')
 tone.data.foreach_set('color',arr.ravel())
 m.update()
 # Non-degenerate on the actual tessellation, including cap triangles.
 m.calc_loop_triangles()
 ids=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',ids.ravel())
 ids=ids[masks[ids[:,0]]];p,q,r=coords[ids].astype(float).transpose(1,0,2)
 q-=p;r-=p
 a=np.abs(q[:,0]*r[:,1]-q[:,1]*r[:,0])*.5
 assert np.min(a)>1.e-10 and np.min(coords)>=0 and np.max(coords)<=1
 m['V527_surface']='PMX_UV / 18 strips and 22 end caps. Original 340 arch vertices unchanged.'
 return dict(tag=tag,uv='PMX_UV',arch_faces=counts[0],arch_uv_equal=bool(np.array_equal(coords[~masks],orig[~masks])),remapped_faces=sum(counts[1:]),strips=len(layout),caps=cap,triangle_count=len(a),new_uv_min_triangle_area=float(a.min()),atlas_coverage_new=float(a.sum()),pmx_uv_sha256=hashlib.sha256(coords.tobytes()).hexdigest(),corner_layer='V527_Alloy',materials=[s.name for s in m.materials])

