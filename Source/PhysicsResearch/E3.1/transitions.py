"""All integer-to-integer transitions. Midpoint positions are a screen, not CCD."""
from kin import *
from scipy.spatial.transform import Rotation
def run(c,st):
 assert st in ['A','C','C1']
 stem=c+'_'+('C1'if st=='C1' else 'C')
 f=P/'pack'/(stem+'.npz')
 assert sha(f)==json.loads(f.with_suffix('.json').read_bytes())['sha']
 t=time.perf_counter();a='A' if st=='A' else 'B'
 with np.load(f)as d:
  anim=d['anim_orig' if st=='A'else'anim']
  x=body_raw(anim);x[:,d[a+'_body_idx']]+=d[a+'_body']*.01
  idx=d[a+'_idx'];dx=d[a+'_dx'];n=len(anim)
 rows=[];details=[]
 sel=[]
 for s in [0,1]:
  h=fingers(s);band=np.setdiff1d(np.flatnonzero(drive.reg==8+s),h);fore=np.flatnonzero(drive.reg==6+s)
  sel.append((np.r_[h,band,fore],len(h),len(h)+len(band)))
 for i in range(n-1):
  mid=(x[i]+x[i+1])*.5;o=obstacle(mid)
  for s,(ix,u,v)in enumerate(sel):
   h=query(np.ascontiguousarray(mid[ix]),*o,120.,True)[:,0]
   rows.append(dict(clip=c,stage=st,from_frame=i+1,side='LR'[s],hand_min_mm=min(h[:u]),band_min_mm=min(h[u:v]),forearm_min_mm=min(h[v:]),all_min_mm=h.min(),inside=int((h<0).sum())))
 del x
 R,B=gl.matrices(anim)
 for k in (938,939,940,941,942,943,944,946):
  ix=gl.sel(k);use=(idx>=ix.start)&(idx<ix.stop)
  raw=gl.skin(R,B,k)*1000
  d=np.zeros_like(raw);d[:,idx[use]-ix.start]=dx[:,use]*.01
  pos=raw+d
  for name,y in [('world',pos),('additive',d)]:
   v=norm(np.diff(y,axis=0),axis=2);acc=norm(np.diff(y,n=2,axis=0),axis=2)
   loc=np.unravel_index(np.argmax(v),v.shape);l2=np.unravel_index(np.argmax(acc),acc.shape)
   details.append(dict(clip=c,stage=st,piece=k,field=name,max_step_mm=v.max(),from_frame=loc[0]+1,vertex=loc[1],p99_step_mm=np.percentile(v,99),max_d2_mm=acc.max(),center=l2[0]+2,vertex2=l2[1],p99_d2_mm=np.percentile(acc,99)))
 out=P/'moves'/f'{c}_{st}'
 csvout(out/'midpoints.csv',rows);csvout(out/'cloth.csv',details)
 summary=dict(seconds=time.perf_counter()-t,source=sha(f),midpoint_sides=len(rows))
 for h in ['hand','band','forearm','all']:
  gap=np.array([r[h+'_min_mm']for r in rows]);r=rows[np.argmin(gap)]
  summary[h]=dict(inside_sides=int(sum(gap<0)),inside_frames=int((gap.reshape(-1,2).min(1)<0).sum()),gt2_sides=int(sum(gap< -2)),min_mm=gap.min(),from_frame=r['from_frame'],side=r['side'])
 print(c,st,summary,flush=True);write(out/'summary.json',summary)
if __name__=='__main__':run(*sys.argv[1:])
