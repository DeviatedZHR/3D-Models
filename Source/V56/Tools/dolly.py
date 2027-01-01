"""Camera blocking only. No dependencies from deformation, root motion or checks."""
timeline=json.loads(s['Q1_clips'])
nt=timeline[-1]['end']-first+1
paths56={}
for seq in timeline:
 title=seq['name']
 if title not in ('变速行走','变向行走','转弯减速','probeWalkA','probeWalkB'):continue
 source={'变速行走':'stride','变向行走':'holdout','转弯减速':'reserve'}.get(title,title)
 xy=np.load(base/'Tools'/(source+'.npz'))['root'][:,:2]
 a=np.arange(10,0,-1)[:,None]/8.
 u=np.vstack([xy[:1]+a*(xy[0]-xy[8]),xy,xy[-1:]+a[::-1]*(xy[-1]-xy[-9])])
 w=np.exp(-.5*(np.arange(-10,11)/3.7)**2);w/=w.sum()
 paths56[title]=np.array([np.convolve(col,w,'valid') for col in u.T]).T
def frame(i):
 f=first+i
 seq=next(a for a in timeline if a['start']<=f<=a['end'])
 name=seq['name'];k=f-seq['start']
 t=k/(seq['end']-seq['start']);v=smooth(t)
 if name in paths56:
  u,b=map(float,paths56[name][k])
  if name=='probeWalkA':return -18+12*v,2.02,(u,b,.84),4.
  if name=='probeWalkB':return -18-32*v,2.02,(u,b,.84),4.
  if name=='变速行走':
   return -10-59*v,1.986-.053*v,(u,b-.032,.824),4.4
  if name=='转弯减速':return 143+12*v,1.975,(u,b,.831),5.35
  return 27-10*v,1.93+.04*v,(u-.027,b-.034,.822),5.4
 if name=='probeArmsB':return 14.-24.*v,2.2,(0.,-.01,.942),3.
 if name=='左手挥手':
  j=smooth((t-.035)/.37)
  return 19.-29.*v,2.16-.785*j,(.055+j*.036,-.028,.939+.393*j),2.8
 return -32+40*v,1.964-.038*v,(0.,-.094,.837+.004*v),4.5
