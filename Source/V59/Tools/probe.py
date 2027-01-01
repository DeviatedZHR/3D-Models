from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(354);update()
for key in ('0010','0012','0422','0423'):
 o=obj(key);k=o.data.shape_keys
 sh=k.key_blocks
 sl=k.animation_data.nla_tracks[0].strips[0]
 print(key,list(sh.keys())[:33],'active',[fc.data_path.split('"')[1]for fc in sl.action.layers[0].strips[0].channelbag(sl.action_slot).fcurves])
 for n in ('LookLeft','LookUp','LookDown','Smile','Joy','Blink','HappyLid','LidArc','A','Ah'):
  if n in sh:
   v=np.empty(len(sh[n].data)*3,'f');w=np.empty_like(v)
   sh[n].data.foreach_get('co',v);sh[n].relative_key.data.foreach_get('co',w)
   d=(v-w).reshape(-1,3);mask=np.linalg.norm(d,axis=1)>.00007
   if mask.any():print(n,'diff',mask.sum(),np.round(1000*(np.array(o.matrix_world.to_3x3())@d[mask].mean(0)),2),np.round(1000*np.max(np.abs(d),0),2))
print('basis',np.array(src.matrix_world).round(3));print([(n,tuple(round(q,3)for q in src.pose.bones[n].head))for n in ['頭','首','上半身2','下半身','左腕','右足首']])
for i in (354,1994,2090,4279):
 s.frame_set(i);update()
 print(i,[(k,tuple(round(q,3)for q in (ks.matrix_world@ks.pose.bones[k].head)))for k in ('DEF-Head','DEF-Foot.L','DEF-Foot.R')])
print('armatures',[(o.name,len(o.pose.bones))for o in s.objects if o.type=='ARMATURE'][:8])
