from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
if mode=='test':
 for module in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(module))
 sample(354)
 order,clips=perform([args[3]])
 physics(order,clips)
 if detail:sample(354);exec(tool('guards'))
s.frame_set(first);update();exec(tool('render'));s.frame_set(354);update();exec(tool('studio'))
cam.parent=None
for marker in s.timeline_markers:
 if marker.camera:marker.camera=None
s.camera=cam
exec(tool('camera'))
for n in args[4:]:
 if n=='cpu':continue
 j=int(n.split('/')[0])
 f=next(q for q in timeline if q['file']==args[3])['start']+j
 s.frame_set(f);update();update_footlights()
 a,sc,mid,el=frame(f)
 if '/'in n:a=float(n.split('/')[1])
 shoot(tag+'-'+args[3]+'-'+n.replace('/','_'),a,sc,mid,342,456,el,4,'Temp')
