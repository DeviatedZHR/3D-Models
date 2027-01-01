from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
import collections
cnt=collections.Counter()
for o in [obj('0938').data.shape_keys,obj('0940').data.shape_keys,ks,src,obj('0943')]:
 if o.animation_data:
  for f in o.animation_data.drivers:
   D=f.driver
   targets=[(v.name,v.type,t.id and t.id.name,t.bone_target,t.transform_type,t.transform_space,t.data_path[:45]) for v in D.variables for t in v.targets]
   if not targets:continue
   for v in targets:cnt[v[1],v[2],v[5]]+=1
   if any(s in f.data_path for s in ['袖内缘松量 L','大腿侧','双肩前伸 L','肩峰展臂 L','抬臂侧摆余量','V532 · 裙片屈髋松量 L']):print(o.name,f.data_path,D.expression,targets)
print(cnt)
print('PARENT',[(o.name,o.parent and o.parent.name)for o in [src,ks,obj('0938'),obj('0972'),carrier]])
