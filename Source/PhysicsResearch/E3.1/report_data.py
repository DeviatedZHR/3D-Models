"""Support orientation and regional continuity summaries; no IK fitting here."""
from kin import *
def read(f):
 with (P/f).open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def palm(clip,label):
 f=clip+'_'+('C1' if label=='C1' else 'C')
 with np.load(P/'pack'/(f+'.npz')) as data:
  a='A'if label=='A' else 'B'
  m=data['anim_orig'] if label=='A' else data['anim']
  X=body_raw(m);X[:,data[a+'_body_idx']]+=data[a+'_body']*.01
 p=[r for r in read(f'seeds/{clip}.csv') if r['phase']=='support']
 rows=[]
 for r in p:
  i=int(r['frame'])-1;side=int(r['side']=='R');w=41+27*side
  j=fingers(side);weights=drive.body['weights'][j]
  j=j[(drive.body['ids'][j][np.arange(len(j)),weights.argmax(1)]==w)]
  h=m[i,[w,w+1,w+7],4:].astype(float)*1000
  assert 'Pinky1' in gl.rig[w+7]['name']
  normal=unit(np.cross(h[1]-h[0],h[2]-h[0]))
  d=query(X[i,j],*obstacle(X[i]),190.,True)
  near=d[:,0].argmin()
  # Compare a plane spanned by the wrist, index MCP and pinky MCP to local leg tangent.
  angle=np.rad2deg(np.arccos(np.clip(abs(d[near,1:4]@normal),0,1)))
  rows.append(dict(clip=clip,stage=label,side=r['side'],frame=i+1,vertex=j[near],n_palm=len(j),signed_min_mm=d[near,0],palm_p50_mm=np.median(d[:,0]),near2=np.count_nonzero((d[:,0]>=0)&(d[:,0]<=2)),near5=np.count_nonzero((d[:,0]>=0)&(d[:,0]<=5)),tilt_deg=angle))
 if clip=='seat':
  print('palm',label,'median tilt',np.median([r['tilt_deg']for r in rows]),'median near2',np.median([r['near2'] for r in rows]),[r for r in rows if r['frame']==64][0])
 return rows
def run():
 palms=[];continuous=[];risk=[];timeinfo=[]
 for c in lengths:
  for stage in ['A','C','C1']:
   stem=f'{c}_{stage}';palms.extend(palm(c,stage))
   a=json.loads((P/f'check/{stem}/summary.json').read_bytes())
   mid=json.loads((P/f'moves/{stem}/summary.json').read_bytes())
   bake=json.loads((P/(f'baseline/{c}.json' if stage=='A'else f'pack/{stem}.json')).read_bytes())
   iktime=0 if stage=='A'else json.loads((P/f'ik/{stem}.json').read_bytes())['time_s']
   seedtime=json.loads((P/f'seeds/{c}.json').read_bytes())['time_s']if stage=='C'else 0
   timeinfo.append(dict(clip=c,stage=stage,seed_s=seedtime,extra_ik_s=iktime,solver_core_s=bake['core_s'],solve_with_io_s=bake['elapsed_s'],review_s=a['seconds'],half_s=mid['seconds']))
   cloth=read(f'moves/{stem}/cloth.csv')
   for group,objects in [('sleeve',[938,939,941,942]),('main',[940,944,946]),('strip',[943])]:
    for field in ['world','additive']:
     x=[v for v in cloth if v['field']==field and int(v['piece'])in objects]
     p=max(x,key=lambda v:float(v['max_step_mm']));y=max(x,key=lambda v:float(v['max_d2_mm']))
     continuous.append(dict(clip=c,stage=stage,part=group,field=field,step_peak=p['max_step_mm'],piece=p['piece'],from_frame=p['from_frame'],vertex=p['vertex'],d2_peak=y['max_d2_mm'],d2_center=y['center'],d2_piece=y['piece'],d2_vertex=y['vertex2']))
   group=read('check/summary/groups.csv')
   for row in group:
    if row['clip']==c and row['stage']==stage and row['metric'] in ['risk_arm_main','risk_skin_sleeve','risk_body_sleeves','risk_hand_main','risk_sleeve_main','risk_cuff_main','risk_hand_metal','risk_hand_leg','risk_hand_shorts','risk8']:risk.append(row)
 csvout(P/'metrics/palm.csv',palms);csvout(P/'metrics/cost.csv',timeinfo)
 csvout(P/'metrics/cloth.csv',continuous);csvout(P/'metrics/risk.csv',risk)
if __name__=='__main__':run()
