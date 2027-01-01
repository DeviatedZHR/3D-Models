"""Cycles. The delivered, editable four-slot action on top of the inherited B1 performance."""
from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('record={}')[0])
from math import sin,cos,pi
def ease(a,b,x):
 v=max(0.,min(1.,(x-a)/(b-a)));return v*v*(3.-2.*v)
def pulse(a,b,c,d,x):return ease(a,b,x)-ease(c,d,x)
def toggle():exec(bpy.data.texts['L1 · 试播表情.py'].as_string(),{})
def states():
 return {k:{v.name:float(v.value) for v in obj(k).data.shape_keys.key_blocks if v.name in ('Blink','LidArc','HappyLid','Smile','Joy','LookUp','LookDown','LookLeft','LookRight')} for k in ('0010','0012','0422','0423')}
def expression_check():
 a=states()
 q=a['0010']
 for x in a.values():
  for k,v in x.items():assert 0<=v<=1. and v==q[k],a
 return q
pre=states();toggle()
assert all(obj(k).data.shape_keys.animation_data.action.name=='L1 · 回眸浅笑' for k in pre)
# Sample the saved Blender slots at the timeline rate before holding the neutral
# body pose at each end. Check that every action channel survives reload.
clip=bpy.data.actions['L1 · 回眸浅笑'].layers[0].strips[0]
samples=[]
for index in range(125):
 s.frame_set(index);update()
 expr=expression_check()
 for group in clip.channelbags:
  for ch in group.fcurves:
   key=ch.data_path.split('"')[1]
   assert abs(ch.evaluate(index)-expr[key])<1e-6
 assert abs(expr['LidArc']-(1.-abs(2.*expr['Blink']-1.)))<2.e-6
 samples.append(states())
toggle()
assert states()==pre and all(obj(k).data.shape_keys.animation_data.action is None for k in pre)
(base/'Audit'/('expression-'+tag+'.json')).write_text(json.dumps(samples,indent=1),'utf8')
d=base/'Temp'/('motion' if detail==100 else 'preview');d.mkdir(exist_ok=True)
r.resolution_x=int(900*detail/100);r.resolution_y=int(1120*detail/100)
c.samples=10 if detail==100 else 4;r.image_settings.compression=14
r.use_compositing=True
events=[]
for i in (range(124) if detail==100 else (0,9,17,19,26,37,49,51,53,57,66,73,81,88,96,102,110,123)):
 body=max(68,min(114,i))
 s.frame_set(body)
 for key,values in samples[i].items():
  for k,v in values.items(): obj(key).data.shape_keys.key_blocks[k].value=v
 update();q=expression_check()
 assert states()==samples[i]
 if i in (19,53,57,96):assert q['Blink']>.998
 if i in (0,123):assert q['Blink']<.001
 # Arc into the smile and pull back with the greeting. All body movement is native.
 approach=pulse(1,48,59,84,i)
 greeting=pulse(59,84,98,123,i)
 start=1.-ease(0,56,i)
 size=.515+.056*start-.112*approach+.694*greeting**1.44
 center=Vector((-.1*greeting**1.44-.009*start,-.017,1.478-.024*start+.032*approach-.208*greeting**1.44))
 az=radians(-38.+55.*ease(-11,58,i)-34.*ease(54,115,i))
 el=radians(3.1+2.6*start-1.6*greeting)
 dr=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 mx=(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4();mx.translation=center+dr*2.8
 cam.matrix_world=mx;cam.data.ortho_scale=size;update()
 dest=d/(tag+'-%03d.png'%i)
 events.append(dict(i=i,body=body,scale=size,angle=math.degrees(az),center=list(center),**q))
 r.filepath=str(dest);bpy.ops.render.render(write_still=True,scene=s.name)
 print(i,q['Blink'],flush=True)
face();assert states()==pre
(base/'Audit'/('motion-'+tag+'-'+str(detail)+'.json')).write_text(json.dumps(events,indent=1),'utf8')
print('Saved action tested on all 4 shape data sets, toggled off and restored.',flush=True)
