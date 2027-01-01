import bpy
B=bpy.data
C=bpy.context
for name in ["01-内搭与袖窿","02-肩部与前襟","03-袖口与星饰","04-胸扣与丝带","05-织纹近看","06-全身站姿","07-举臂到坐起","08-织纹图集与采样"]:
 im=B.images.load('D:/model/V54.1/Delivery/'+name+'.png',check_existing=True)
 im.name='V54.1 · '+name
 print(im.name,list(im.size))
print('3D',len([a for a in B.scenes if a.name.startswith('V54.1')]),C.scene.name)
print('areas',[(a.type,a.width,a.height)for a in C.screen.areas])
