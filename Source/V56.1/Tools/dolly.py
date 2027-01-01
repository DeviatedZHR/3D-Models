"""Single uninterrupted camera, computed from the carrier path only."""
timeline=json.loads(s['R1_clips'])
nt=timeline[-1]['end']-first+1
paths={}
for j,seq in enumerate(timeline):
 title=seq['name'];file={'转身走近 · 挥手问候':'arrival','起步与侧转':'start','大角度转身':'loop','弧线行走':'arc'}.get(title,title)
 m=seq['end']-seq['start']+1
 d=np.load(base/'Tools'/(file+'.npz'))
 xy=d['root'][:,:2]
 w=np.exp(-.5*(np.arange(-15,16)/5.5)**2);w/=w.sum()
 ext=np.pad(xy,((15,m-len(xy)+15),(0,0)),mode='edge')
 paths[title]=np.array([np.convolve(c,w,'valid') for c in ext.T]).T
def frame(i):
 f=first+i
 seq=next(a for a in timeline if a['start']<=f<=a['end'])
 k=f-seq['start'];t=k/(seq['end']-seq['start']);name=seq['name']
 u,b=map(float,paths[name][k])
 if name=='转身走近 · 挥手问候':
  h=smooth((t-.345)/.145);j=smooth((t-.562)/.24);v=smooth((t-.06)/.81);end=smooth((t-.837)/.161)
  angle=-124-56*v-6*smooth((t-.64)/.34)
  return angle,1.995+.15*h-.731*j-.110*end,(u-.078*j-.006*end+.054*smooth((t-.910)/.090),b+.025+.042*j,.834+.106*h+.369*j-.016*end),5.9-3.55*v
 return 10+32*smooth(t),2.035,(u,b,.84),5.4
