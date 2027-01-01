from pathlib import Path
exec((Path(__file__).parent/'identity.py').read_text('utf8').split('def inspect(path):')[0].replace("cache[t]=digest([rows,links])","cache[t]=[rows,links]").replace("m.name:digest([list","m.name:([list"))
sel='V54.1 · 0938 / 深蓝人字纹'
def compare(a,b,where=''):
 if a==b:return
 if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)) and len(a)==len(b):
  for j,(x,y) in enumerate(zip(a,b)):compare(x,y,where+'/'+str(j))
 elif isinstance(a,dict) and isinstance(b,dict) and set(a)==set(b):
  for k in a:compare(a[k],b[k],where+'/'+str(k))
 else: print(where,str(a)[:110],str(b)[:110])
def getmat(f):
 s=load(f)
 print('camera',s.camera.name,[(c.name,[v.name for v in c.animation_data.action.slots] if False else c.animation_data.action.name if c.animation_data and c.animation_data.action else '')for c in (s.camera,s.camera.data)])
 print('world',s.world.name)
 return material_data()[0]
a,b=getmat(parent),getmat(candidate)
compare(a,b)
s=bpy.context.scene;s.camera=bpy.data.objects['Q1 · 动态实测'];s.frame_set(0);bpy.context.view_layer.update()
c=material_data()[0]
print('matched', a==c)
compare(a,c)
