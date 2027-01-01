import bpy,numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
R=p.parents[1]
def curves(x):
 a=x.animation_data
 if not a or not a.action:return {}
 return {(f.data_path,f.array_index):f for l in a.action.layers for t in l.strips for u in t.channelbags for f in u.fcurves}
def frame_data():
 seen={}
 for label,src in [('independent', R/'_work/v40/extra/held.blend'),('master',next((R/'V43').glob('*制作母版.blend')))]:
  bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
  s=bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith('01'))
  s.frame_set(701)
  print(label,'FPS',s.render.fps,s.frame_start,s.frame_end)
  r=s.objects['RIG_FEMEND']
  for o in s.objects:
   if o.animation_data and o.animation_data.action: print(o.name,o.animation_data.action.name,len(curves(o)),o.animation_data.action.frame_range[:],len(o.animation_data.nla_tracks))
  print(len([o for o in s.objects if o.type=='MESH'and o.data.shape_keys and curves(o.data.shape_keys)]),'objects w/mesh animation')
  fc=curves(r)
  seen[label]=set(fc.keys())
  if label=='independent':
   data=[[n,i,[f.evaluate(t)for t in range(701,798)]]for (n,i),f in fc.items()]
   (p/'independent.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
  else:print('nla',[(t.name,t.mute)for t in r.animation_data.nla_tracks])
 print('new',len(seen['independent']-seen['master']),list(seen['independent']-seen['master'])[:8])
 print('prior',len(seen['master']-seen['independent']),list(seen['master']-seen['independent'])[:8])
if __name__=='__main__':frame_data()