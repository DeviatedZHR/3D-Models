"""Interpolation and motion guard for the 56 within-window transitions (not CCD)."""
from arm import *
def main():
 folder=sys.argv[1] if len(sys.argv)>1 else "data"
 assert folder in ("data","dataC")
 rows=[];guards=[];other=[]
 for c,groups in windows.items():
  dat=dict(np.load(P/folder/(c+'.npz')))
  a=dat['anim_orig'];b=dat['anim']
  orig=motion(c)[dat['frames']-1]
  assert np.array_equal(a,orig)
  fixed=np.setdiff1d(np.arange(156),branch(37)+branch(64))
  assert np.array_equal(a[:,fixed],b[:,fixed])
  pa=[r['parent'] for r in gl.rig]
  # Rigid world changes applied to the complete descendants preserve local channels.
  for j in branch(37)+branch(64):
   parent=pa[j]
   def rel(x):
    R,X=gl.matrices(x)
    return R[:,parent].swapaxes(1,2)@R[:,j],mv(R[:,parent].swapaxes(1,2),X[:,j]-X[:,parent])*1e3
   ra,xa=rel(a);rb,xb=rel(b)
   d=degrees(logR(ra.swapaxes(1,2)@rb));p=norm(xa-xb,axis=1)
   if j not in [37,39,41,64,66,68]:assert max(d)<.001
   guards.append(dict(clip=c,joint=j,name=gl.rig[j]['name'],relative_angle_deg=max(d),parent_position_error_mm=max(p),relative_length_error_mm=max(abs(norm(xa,axis=1)-norm(xb,axis=1)))))
  for lab,m in [('A',a),('B',b)]:
   x=body_raw(m)
   x[:,dat[lab+'_body_idx']]+=dat[lab+'_body'].astype(float)*.01
   for i,k in enumerate(dat['frames'][:-1]):
    if dat['frames'][i+1]!=k+1:continue
    v=(x[i]+x[i+1])*.5;o=obstacle(v)
    for s in (0,1):
     h=fingers(s)
     d=query(v[h],*o,130.,True)[:,0]
     rows.append(dict(clip=c,stage=lab,frame=k+.5,side='LR'[s],min_gap_mm=min(d),inside=int((d<0).sum()),closest=h[d.argmin()]))
  for lo,hi,phase in groups:
   ss=(dat['frames']>=lo)&(dat['frames']<=hi)
   for s in (0,1):
    j=41+27*s
    vx=[]
    for m in [a,b]:
     z=m[ss,j,4:].astype(float)*1000
     vx.append(z)
    u,v=vx;off=v-u
    other.append(dict(clip=c,lo=lo,side='LR'[s],hypothesis=phase,correction_start_mm=norm(off[0]),correction_end_mm=norm(off[-1]),
       max_d1_mm=norm(np.diff(off,axis=0),axis=1).max(),max_d2_mm=norm(np.diff(off,n=2,axis=0),axis=1).max(),
       path_in_mm=norm(np.diff(u,axis=0),axis=1).sum(),path_out_mm=norm(np.diff(v,axis=0),axis=1).sum()))
 for key,z in [('interpolation',rows),('relative_channels',guards),('deltas',other)]:table(P/folder/f'{key}.csv',z)
 for k in ['A','B']:
  v=[r for r in rows if r['stage']==k];print(k,'half steps',len(v),'worst',min(v,key=lambda r:r['min_gap_mm']),'bad',sum(r['inside']>0 for r in v))
 print('parent deviations',max(r['parent_position_error_mm']for r in guards))
if __name__=='__main__':main()
