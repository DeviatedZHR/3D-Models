from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(first);update();exec(tool('render'));s.frame_set(354);update();exec(tool('studio'))
assert mode=='read'
cam.parent=None
exec(tool('dolly'))
if s.use_preview_range:nt=s.frame_preview_end-first+1
r.image_settings.compression=14
events=[]
folder='Temp/film' if detail>=60 else 'Temp/proof'
(base/folder).mkdir(exist_ok=True)
frames=range(nt) if detail>=60 else [0,19,32,51,72,96,111,114,123,130,141,164,193,201,205,211,224,238,252,260,270,290,310,323]
if args[3:]:
 if args[3]=='part':frames=range(int(args[4]),nt,int(args[5]))
 else:frames=[int(q) for q in args[3:]]
for i in frames:
 s.frame_set(first+i);update();update_footlights()
 angle,scale,center,el=frame(i)
 shot=tag+'-%03d'%i
 shoot(shot,angle,scale,center,int(9*detail),int(12*detail),el,6 if detail>=60 else 5,folder)
 events.append([i,first+i,angle,scale,center,el])
(base/'Audit'/('camera-'+tag+'-'+str(detail)+'-'+str(frames[0])+'.json')).write_text(json.dumps(events,indent=1),'utf8')
