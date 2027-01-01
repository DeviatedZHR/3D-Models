"""L1. One four-slot action. Unassigned by default, including its keys. 24 fps."""
from math import cos,pi
AN='L1 · 回眸浅笑'
def ease(a,b,x):
 v=max(0.,min(1.,(x-a)/(b-a)));return v*v*(3.-2.*v)
def pulse(a,b,c,d,x):return ease(a,b,x)-ease(c,d,x)
def expression(i):
 # A short saccade, an ordinary blink, a held smile, then a greeting.
 one=pulse(16,18.65,19.4,23.4,i)
 closed=pulse(45.2,53,60,69.5,i)
 short=pulse(92.8,95.8,96.9,101.4,i)
 focus=pulse(7,17,31,44,i)
 slow=pulse(29,50,62,76,i)
 welcome=pulse(72,83,99,114,i)
 live=pulse(0,8,112,124,i)
 blink=one+short+closed
 b=blink+(1.-blink)*(.017*focus+.046*welcome+.011*live)
 # Dampen gaze at closure so the lashes meet identically on both sides.
 x=(.22*pulse(0,6,11,15,i)-.12*pulse(13,17,26,31,i)-.027*focus-.112*pulse(68,73,97,101,i)+.026*pulse(100,106,109,116,i))*(1.-blink)**2
 y=(.051*focus+.063*welcome-.054*pulse(33,39,42,49,i))*(1.-blink)**2
 smile=.05*live+.032*focus+.081*slow+.293*welcome
 joy=.018*live+.058*slow+.141*welcome
 h=b*(.155+.31*slow+.14*welcome)
 return dict(Blink=b,LidArc=1.-abs(2.*b-1.),HappyLid=h,LookLeft=max(-x,0.),LookRight=max(x,0.),LookDown=max(-y,0.),LookUp=max(y,0.),Smile=smile,Joy=joy)
def build():
 assert not bpy.data.actions.get(AN)
 a=bpy.data.actions.new(AN);a.use_fake_user=True
 lay=a.layers.new('随视线与微笑');strip=lay.strips.new(type='KEYFRAME')
 for code in ['0010','0012','0422','0423']:
  q=obj(code).data.shape_keys
  slot=a.slots.new(id_type='KEY',name=code)
  bag=strip.channelbags.new(slot)
  for key in expression(0):
   if key not in q.key_blocks:continue
   f=bag.fcurves.new(q.key_blocks[key].path_from_id('value'),index=0,group_name=code)
   f.keyframe_points.add(125)
   for i,p in enumerate(f.keyframe_points):
    p.co=(float(i),expression(i)[key]);p.interpolation='LINEAR'
   f.update()
 a['L1_fps']=24
 a['L1_note']='四个 KEY 槽对应同名编号。使用文本「L1 · 试播表情.py」挂接或卸下。'
 t=bpy.data.texts.new('L1 · 试播表情.py');t.write((base/'Tools/toggle.py').read_text('utf8'));t.use_fake_user=True;t.use_module=False
 s['V553_试播']='在文本编辑器中选择 L1 · 试播表情.py，运行一次挂接，再运行一次恢复。源文件默认不挂接。'
 print('New action',a.name,[(q.slot_handle,len(q.fcurves)) for q in strip.channelbags],flush=True)
build()
