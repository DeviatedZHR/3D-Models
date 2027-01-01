from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/render.py').read_text('utf8'))
exec((base/'Tools/studio.py').read_text('utf8'))
assert mode=='read'
def ease(a,b,i):
 t=min(1.,max(0.,(i-a)/(b-a)));return t**3*(10+t*(-15+6*t))
def frame(i):
 close=ease(4,34,i)-ease(48,92,i)
 wave=ease(-1,22,i)-ease(57,89,i)
 bow=ease(86,114,i)-ease(135,162,i)
 # First follow the hand, then keep the whole figure visible through recovery.
 angle=13.-10*ease(-14,51,i)+20*ease(47,121,i)-14*ease(117,189,i)
 zoom=1.913-.698*close
 mid=(-.008-.015*wave-.05*bow,-.027-.079*wave-.057*bow,.853+.323*close-.027*bow)
 return [angle,zoom,mid,4.8-2.*close]
r.image_settings.compression=14
events=[]
folder='Temp/film' if detail==100 else 'Temp/proof'
(base/folder).mkdir(exist_ok=True)
for i in (range(175) if detail==100 else (0,16,28,36,52,71,87,115,129,150,174)):
 s.frame_set(180+i);update()
 angle,scale,center,el=frame(i)
 shot='M1-%03d'%i
 shoot(shot,angle,scale,center,int(9*detail),int(12*detail),el,9 if detail==100 else 4,folder)
 events.append([i,180+i,angle,scale,center,el])
(base/'Audit'/('camera-'+str(detail)+'.json')).write_text(json.dumps(events,indent=1),'utf8')
