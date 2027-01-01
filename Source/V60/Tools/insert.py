"""Matched back and fabric detail shots, render-only cameras. Same action clock."""
from pathlib import Path
exec((Path(__file__).parent/'shoot.py').read_text('utf8').split('for i in frames:')[0])
assert (mode=='base')==('original' in args)
if 'post' in args:
 exec(tool('mesh'));exec(tool('edging60'));install_edging60()
 exec(tool('belt60'));install_belt60()
cam.name='V60 · 补充机位 / 同刻'
cam.rotation_mode='QUATERNION';cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36.;cam.data.dof.use_dof=False
r.resolution_x=9*detail;r.resolution_y=12*detail
r.filepath=str(folder/('insert####'));r.use_file_extension=True
s.use_preview_range=False
cuts=[(110,198),(306,371)]
def focus(i):
 root,head=paths;target=root[i].copy()
 if i<230:
  target[2]=1.04+.37*target[2]
  az=math.radians(116.-18*ease((i-103)/100.))
  dist=3.38;height=.264;span=1.485
  target+=np.array([.068,.066,0.])
 else:
  target[2]=1.094+.39*target[2]
  target[1]-=.101
  az=math.radians(-17.+8*ease((i-302)/74.))
  dist=3.12;height=.038;span=.722
 ob=Vector(target);pos=ob+Vector((dist*math.sin(az),-dist*math.cos(az),height))
 return pos,(ob-pos).to_track_quat('-Z','Y'),36.*(pos-ob).length/span
def key(i):
 loc,q,l=focus(i);cam.location=loc;cam.rotation_quaternion=q;cam.data.lens=l
 cam.keyframe_insert('location',frame=i+first);cam.keyframe_insert('rotation_quaternion',frame=i+first);cam.data.keyframe_insert('lens',frame=i+first)
def cb(sc,dg=None):
 f=sc.frame_current
 p=folder/('insert'+str(f)+'.png')
 loc,q,l=focus(f-first)
 assert sc.camera==cam and p.is_file()
 z=dict(frame=f,source=meta['sha256'],device=c.device,samples=ss,quality=detail,sha=hashlib.sha256(p.read_bytes()).hexdigest(),camera=[list(loc),list(q),l])
 p.with_suffix('.json').write_text(json.dumps(z),'utf8')
if 'pick' in args:
 for i in frames:
  s.frame_set(first+i)
  cam.location,cam.rotation_quaternion,cam.data.lens=focus(i);update()
  r.filepath=str(folder/('insert'+str(first+i)+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
else:
 for a,b in cuts:
  for i in range(a,b):key(i)
 def curves(o):
  ad=o.animation_data;return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 for a,b in cuts:
  for i in range(a,b):
   loc,q,l=focus(i)
   for fcu in curves(cam):
    exp=(loc if fcu.data_path=='location' else q)[fcu.array_index]
    assert abs(fcu.evaluate(first+i)-exp)<.00001
   assert abs(curves(cam.data)[0].evaluate(first+i)-l)<.0001
 bpy.app.handlers.render_write.append(cb)
 for a,b in cuts:
  s.frame_start=first+a;s.frame_end=first+b-1;s.frame_step=1;s.frame_set(s.frame_start);update()
  bpy.ops.render.render(animation=True,scene=s.name)
