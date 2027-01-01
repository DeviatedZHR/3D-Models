from pathlib import Path
exec(Path(__file__).with_name('stills.py').read_text('utf8').split("an=json")[0])
s.frame_set(1);controls=['gazeX','gazeY','blink','smile','joy','surprise','puzzled','focus','aa','ee','oh'];keys=['LookRight','LookUp','Blink','Smile','Joy','Surprise','Doubt','Focus','Aa','Ee','Oh']
ctrl=s.objects['37 · 表情与视线'];ctrl.animation_data_clear()
for n,d in {'smile':dict(gazeX=-.7,smile=.8),'half':dict(blink=.5),'shut':dict(blink=1.),'aa':dict(aa=.9),'ee':dict(ee=.88),'oh':dict(oh=.94),'look':dict(gazeX=.8,gazeY=.45),'doubt':dict(puzzled=.92)}.items():
 for k in controls:ctrl[k]=float(d.get(k,0.))
 ctrl.update_tag()
 if tag!='A':
  W={key:max(ctrl[k],0.)for k,key in zip(controls,keys)}
  W.update(LookLeft=max(-ctrl['gazeX'],0.),LookDown=max(-ctrl['gazeY'],0.),HappyLid=ctrl['joy']*ctrl['blink'],LidArc=1.-abs(2.*ctrl['blink']-1.))
  for i in [10,12,422,423]:
   o=s.objects['Game_%04d'%i];q=o.data.shape_keys
   if not q:continue
   q.animation_data_clear()
   for t in list(q.key_blocks)[1:]:t.value=W.get(t.name,0.)
 s.frame_set(1);bpy.context.view_layer.update();cam(518,402,(0,-.06,1.525),.337,4,2);s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)

