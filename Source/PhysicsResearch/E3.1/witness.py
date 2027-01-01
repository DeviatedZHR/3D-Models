"""Separate C's frozen obstacle approximation from skinning and float errors."""
from kin import *
def run():
 rows=[]
 for c in lengths:
  m=motion(c)
  A=np.load(P/f'pack/{c}_C.npz')
  def surface(f,stage,i):
   u=body_raw((f['anim_orig'] if stage=='A' else f['anim'])[i:i+1])[0]
   u[f[stage+'_body_idx']]+=f[stage+'_body'][i]*.01
   return u
  for st in ['C','C1']:
   Z=np.load(P/f'pack/{c}_{st}.npz')
   with (P/f'check/{c}_{st}/hands.csv').open(encoding='utf-8-sig')as h:rr=list(csv.DictReader(h))
   for key,vert in [('depth_mm','deepest_vertex'),('forearm_depth_mm','forearm_deepest_vertex'),('wrist_band_depth_mm','wrist_band_deepest_vertex')]:
    for side in 'LR':
     group=[r for r in rr if r['side']==side]
     worst=max(group,key=lambda r:float(r[key]))
     for r in group:
      if float(r[key])<=0 or (r!=worst and key!='depth_mm'):continue
      i=int(r['frame'])-1;j=int(r[vert]);v=surface(A,'A',i);x=surface(Z,'B',i);target=x[j:j+1]
      oa=obstacle(v);oz=obstacle(x)
      onA=query(target,*oa,160.,True)[0]
      onB=query(target,*oz,160.,True)[0]
      b=oz[1][int(onB[4])]
      assert abs(onB[0]+float(r[key]))<1.e-4
      rows.append(dict(clip=c,stage=st,side=side,part=key,frame=i+1,peak=int(r==worst),point=j,query_original_mm=onA[0],query_updated_mm=onB[0],triangle=' '.join(map(str,b)),regions=' '.join(map(str,drive.reg[b])),max_surface_motion_mm=norm(x[b]-v[b],axis=1).max(),bones=' '.join(map(str,drive.body['ids'][j])),weights=' '.join(map(str,drive.body['weights'][j]))))
  print(c,[(r['stage'],r['part'],r['frame'],round(r['query_original_mm'],3),round(r['query_updated_mm'],3))for r in rows if r['clip']==c and r['peak']])
 csvout(P/'metrics/residuals.csv',rows)
if __name__=='__main__':run()
