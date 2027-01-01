import bpy
def apply(sc,ob):
 o=ob['0940'];keys=o.data.shape_keys.key_blocks
 for name,i,d in [('外展上举 R',205,[0,2.45,-2]),('双肩前伸 R',192,[-.75,2.25,.1]),('双肩前伸 R',196,[1.7,1.35,-.45])]:
  v=next(k for k in keys if name in k.name).data[i]
  v.co=[a+b*.001 for a,b in zip(v.co,d)]
 o.data.shape_keys.update_tag();o.data.update();bpy.context.view_layer.update()
 return dict(offsets=[205,192,196])
