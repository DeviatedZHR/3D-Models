"""Reattach the HOLD clip to the production rig using the matching archived V40 source action."""
import bpy,json,numpy as np
from pathlib import Path
from turnsource import curves
p=Path(__file__).resolve().parent
def extend(s):
 s.frame_set(1)
 original={(n,i):v for n,i,v in json.loads((p/'independent.json').read_text('utf8'))}
 r=s.objects['RIG_FEMEND']
 assert set(original)<=set(curves(r))
 for (n,i),f in curves(r).items():
  if (n,i) not in original:
   print('HOLD RESET',n,i,float(f.evaluate(1276)))
   if 'Wing' in n: value=float(i==0)
   elif 'ShoulderSticky' in n:value=1.
   else:raise KeyError(n)
   vs=[value]
  else:vs=original[n,i]
  keys=f.keyframe_points
  j=len(keys);assert keys[-1].co[0]<=1276.
  keys[-1].interpolation='CONSTANT'
  keys.add(len(vs))
  for k,v in enumerate(vs):
   a=keys[k+j];a.co=(1301+k,float(v));a.interpolation='LINEAR'
  f.update()
 r.animation_data.action.name='44 · 主片 701–1276 | HOLD 独立 1301–1397'
 r.update_tag()
 for x in s.objects:
  if x.type=='MESH' and x.data.shape_keys:owner=x.data.shape_keys
  elif x.name=='37 · 表情与视线':owner=x
  else:continue
  for (n,i),f in curves(owner).items():
   if abs(f.evaluate(1301))<1.e-7:continue
   if f.keyframe_points[-1].co[0]>1276.:continue
   print('reset key',x.name,n,i,f.evaluate(1301))
   f.keyframe_points[-1].interpolation='CONSTANT'
   key=f.keyframe_points.insert(1301,0.)
   key.interpolation='LINEAR';f.update()
 s.timeline_markers.new('44 · HOLD 独立转身 / 97 帧',frame=1301)
 s.frame_end=1397;s.frame_start=701
 s.use_preview_range=True;s.frame_preview_start=701;s.frame_preview_end=1276
 s.frame_set(1)
if __name__=='__main__':
 from baseline import dataset,poses
 s,arms,bones,items,fit,args=dataset(True,'制作母版',True)
 extend(s)
 h=np.load(p.parents[1]/'_work/v40/extra/hold.npz')
 m=h['mat'];print('target',m.shape)
 assert np.array_equal(h['names'],[b.name for b in arms[0].pose.bones])
 master=np.load(p/'Frames/baseline_master0.npz')
 game=np.load(p/'Frames/baseline_game0.npz')
 result=[]
 for f in [1,701,844,1192,1276,1301,1344,1397]:
  s.frame_set(f)
  sample=poses(arms[:1])
  ref=master['pose'][np.flatnonzero(master['frames']==f)[0],:1017] if f<=1276 else m[f-1301]
  d=abs(ref-sample).max((1,2))
  import collar
  print('frame',f,np.max(d),np.sum(d>.0001),bones[np.argmax(d)],'target mm', (np.linalg.norm(collar.world(items['Game_0940'])-game['Game_0940'][np.flatnonzero(game['frames']==f)[0]],axis=-1)*1000).mean(),flush=True)
