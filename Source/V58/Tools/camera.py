"""Independent motions separated by straight cuts, handheld-free orthographic camera."""
timeline=json.loads(s['T1_clips'])
paths={}
for clip in timeline:
 k=clip['file'];m=clip['end']-clip['start']+1
 d=np.load(base/'Tools'/(k+'.npz'))
 w=np.exp(-.5*(np.arange(-9,10)/3.)**2);w/=w.sum()
 def filter_curve(x):return np.convolve(np.pad(x,(9,9),mode='edge'),w,'valid')
 xyz=d['root'] if 'root'in d else np.zeros((m,3))
 paths[k]=np.stack([filter_curve(x) for x in xyz.T],axis=-1)
def frame(f):
 clip=next(c for c in timeline if c['start']<=f<=c['end'])
 i=f-clip['start'];t=i/(clip['end']-clip['start']);k=clip['file']
 u,b,h=map(float,paths[k][i]);v=smooth(t)
 if k.startswith('spin'):
  sg=-1 if k=='spinB' else 1
  return sg*(26.-50.*v),1.996,(u,b-.011,.809),5.+4*v
 if k.startswith('fold'):
  a=37.+37.*v
  return a,1.974+.87*h,(.0,.009+.49*b,.806+.52*h),6.7
 if k=='probeArmsReach':
  return 31.-25.*v,1.744,(0.,-.017,1.123),4.6
 if k.startswith('probeArms'):
  return -21.+37.*v,2.18-.064*v,(0.,-.015,.918),2.8+1.3*v
 raise KeyError(k)
