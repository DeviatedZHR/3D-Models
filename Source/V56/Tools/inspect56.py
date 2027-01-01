from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for o in [ks,src,carrier,obj('0010').data.shape_keys,obj('0938').data.shape_keys,get('Dress')]:
 ad=o.animation_data
 print(o.name,'active',ad and ad.action and ad.action.name,'list',[(r.action.name,r.frame_start,r.frame_end,r.extrapolation)for t in ad.nla_tracks for r in t.strips] if ad else None)
for k in ('Dress','0940','0938','0939','0941','0942','0943','0972','Cascade','Trim'):
 o=get(k);m=evaluate(o).data
 print(k,len(o.data.vertices),len(m.vertices),list(q.name for q in o.modifiers if q.show_render and q.type=='NODES')[-5:])
for name in ('左腕','左ひじ','左手首','左足','左ひざ','左足首','上半身','上半身1','上半身2','頭'):
 b=src.pose.bones[name];print(name,coords(b.head),np.array(b.rotation_quaternion).round(4))
for f in [354,540,863,870]:
 sample(f)
 print(f,'path',tuple(carrier.location),'wing',np.array(ks.pose.bones['V36-Wing-U.L'].rotation_quaternion).round(4))
 for k in ('0938','0940'):
  print(k,[(b.name,round(b.value,3))for b in get(k).data.shape_keys.key_blocks if abs(b.value)>.005][:14])
