from pathlib import Path
exec(Path('V61/Tools/base.py').read_text('utf8'))
code=bpy.data.texts['W1 · 重新解算.py'].as_string()
exec(code.split('result61=recalc61()')[0])
for t in ks.animation_data.nla_tracks:
 for st in t.strips:
  a=st.action
  if not a or 'KS61_range' not in a:continue
  print(list(a['KS61_range']),len(t.strips),st.frame_start,st.frame_end,st.extrapolation,t.mute,st.mute,t.lock,st.use_animated_time,st.use_animated_influence,st.influence,st.scale,st.repeat,st.blend_type,len(st.modifiers),a.get('KS61_check')==signature61(a),s.frame_preview_start,s.frame_preview_end,flush=True)
exec(code.replace('st.influence!=1 or ','').replace(' or t.lock',''))
