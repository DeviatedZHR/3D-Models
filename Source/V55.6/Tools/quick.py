from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'));exec(tool('render'))
cam.parent=None
for shot in args[3:]:
 f,angle=map(int,shot.split('/'));sample(f)
 h=ks.matrix_world@ks.pose.bones['DEF-Spine'].head
 print(f,'hip',coords(h),flush=True)
 if f>=636 and f<=771:
  for k in ['0940','Dress','Cascade','0972','0612','0635','0953','0941','0942']:
   v,t=surface(k)
   if k=='0972':v=v[(v[:,2]>.43)&(v[:,1]>.055)&(abs(v[:,0])<.169)]
   if len(v):
    sub=v[(abs(v[:,0])<.221)&(v[:,1]>.21)&(v[:,1]<.50)]
    print(k,coords(v[v[:,2].argmin()]),round(1000*float(min(sub[:,2])),2) if len(sub) else None)
 fac=max(0,(1.04-h.z)/.326)
 shoot('%s_%s_%s'%(tag,f,angle),angle,1.94-.3*fac,(0,h.y*.48,.835-.157*fac),detail*3,detail*4,5,5)
