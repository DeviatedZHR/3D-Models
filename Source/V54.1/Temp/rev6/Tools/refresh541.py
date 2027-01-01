import bpy,mathutils,math
c=bpy.context
cases=[('front16','站姿正面'),('stand16','站姿侧面'),('back16','屈髋斜后'),('squat16','半蹲'),('contact16','落座'),('gray16','坐姿灰模'),('rise16','起身'),('rear16','坐稳后幅'),('leaving16','起身后幅'),('sitting16','坐稳侧面'),('upper16','内搭举臂'),('cross16','内搭交臂'),('oblique16','内搭斜侧'),('inner16','内搭正侧'),('hug16','外衣交臂'),('lift16','外衣举臂'),('yoke16','内搭正面'),('yokeback16','内搭背面'),('waistback16','外衣背腰'),('edge541','新袖窿'),('detail541','袖口星饰'),('top541','俯视肩口'),('final541','着装正面')]
def label(ob):return ob.name
processed=0
for j,(key,name) in enumerate(cases):
 sn='V54.1 · '+str(j+1)+'  '+name+'   A1  |  B1'
 s=bpy.data.scenes.get(sn)
 if s is None or s.get('preview')!='V54.1 static pair':
  continue
 old=sorted([ob for ob in s.objects if ob.name.startswith('V541_'+key+'_')],key=label)
 if len(old)!=2:continue
 if s.get('revision541')=='6d1626b7':continue
 c.window.scene=s
 bpy.ops.import_scene.gltf(filepath='D:/model/V54.1/Mapping/'+key+'.glb')
 imported=sorted([ob for ob in s.objects if ob.name.startswith('V541_'+key+'_') and ob not in old],key=label)
 assert len(imported)==2
 for a,b in zip(old,imported):
  assert a.name.split('_F')[0]==b.name.split('_F')[0] and len(b.data.vertices)>0 and (len(a.data.vertices)==len(b.data.vertices) or "_B1_" in a.name)
  a.data=b.data
  a['revision541']='6d1626b7'
  bpy.data.objects.remove(b,do_unlink=True)
 s['revision541']='6d1626b7'
 processed+=1
 print('updated',sn)
for im in bpy.data.images:
 if im.name.startswith('V54.1 · 0') and im.source=='FILE':im.reload()
print('total',processed,'verified',len([sc for sc in bpy.data.scenes if sc.get('revision541')=='6d1626b7']))
c.window.scene=bpy.data.scenes.get('V54.1 · 23  着装正面   A1  |  B1')
