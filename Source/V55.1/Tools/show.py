# F1 only. Use one continuous part of the inherited body action, at source speed.
from pathlib import Path
from math import sin,cos,pi
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('record={}')[0])
d=base/'Temp'/'turn';d.mkdir(exist_ok=True)
def ease(a,b,x):
 v=max(0,min(1.,(x-a)/(b-a)));return v*v*(3.-2.*v)
def bump(a,b,c,d,x):return ease(a,b,x)-ease(c,d,x)
c.samples=8 if detail==100 else 4
r.resolution_x=round(900*detail/100);r.resolution_y=round(1200*detail/100)
events=[]
for idx in (range(144) if detail==100 else (0,26,37,43,50,62,73,87,99,109,116,133,143)):
 idx=int(idx);dest=d/(tag+'-%03d-%03d.png'%(detail,idx))
 timep=idx/24
 fr=min(109,max(73,idx+73-26))
 smile=bump(.38,1.32,2.39,3.37,timep)
 glance=bump(.33,.91,1.66,2.42,timep)-.51*bump(2.72,3.31,3.6,4.18,timep)
 warm=bump(3.25,4.74,5.14,5.89,timep)
 shut=bump(4.13,4.34,4.64,4.97,timep)
 blink=bump(.65,.769,.808,.98,timep)+bump(2.65,2.761,2.815,2.992,timep)+shut
 s.frame_set(fr)
 face(blink,.54*smile+.56*warm,.32*smile+.114*warm,.24*glance,.047*glance)
 for id in ('0010','0012','0422','0423'):
  ks=obj(id).data.shape_keys.key_blocks
  if 'HappyLid' in ks:ks['HappyLid'].value=blink*(.455*warm+.32*smile)
 # Rise from the hem to the greeting. Settle into a quiet close-up for the smile.
 u=ease(.12,2.01,timep);v=ease(2.35,4.32,timep);w=ease(4.82,6.,timep)
 hold=bump(.76,1.48,2.04,2.86,timep)
 scale=1.88-.536*u-.887*v+.062*w
 center=Vector((-.093*hold,-.017,.852+.339*u+.302*v-.025*w))
 theta=-8+24*ease(.0,5.5,timep);az=radians(theta);el=radians(1.6+v)
 dr=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 mx=(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4()
 mx.translation=center+dr*2.8
 cam.matrix_world=mx;cam.data.ortho_scale=scale
 events.append([idx,fr,blink,smile,warm,glance,theta,scale,list(center)])
 r.filepath=str(dest);update();bpy.ops.render.render(write_still=True,scene=s.name)
(base/'Audit'/('turn-'+tag+'-'+str(detail)+'.json')).write_text(json.dumps(events),'utf8')
