"""Camera path sampling only. Character, clothing and pose actions are left as authored."""
timeline=json.loads(s['S1_clips']);nt=timeline[-1]['end']-first+1
paths={}
for seq in timeline:
 title=seq['name'];file=seq.get('file',{'落座与起身':'chairA','侧身坐起':'chairB'}.get(title,title))
 d=np.load(base/'Tools'/(file+'.npz'))
 m=seq['end']-seq['start']+1
 w=np.exp(-.5*(np.arange(-10,11)/3.45)**2);w/=w.sum()
 def filtered(x):return np.convolve(np.pad(x,(10,m-len(x)+10),mode='edge'),w,'valid')
 paths[title]=[file,np.stack([filtered(x)for x in d['root'].T],axis=-1),filtered(d['yaw']),filtered(d['drop']) if 'drop'in d else np.zeros(m)]
def frame(i):
 f=first+i
 seq=next(a for a in timeline if a['start']<=f<=a['end'])
 k=f-seq['start'];t=k/(seq['end']-seq['start']);name=seq['name']
 file,path,yaw,depth=paths[name]
 u,b,h=map(float,path[k]);a=math.degrees(yaw[k])
 if file.startswith('chair'):
  q=float(depth[k]);v=smooth((t-.22)/.525)
  return 59.-83.*v,1.954-.276*q,(0.,.122+.046*q,.823-.162*q),6.3+3.4*v
 if file=='b57Left':return -8+56*smooth(t),1.95,(u+.034,b-.045,.812),5.6
 if file=='b57Right':return 129-61*smooth(t),1.98,(u,b,.809),6.2
 if file=='b57Back':return -37-12*smooth(t),1.99,(u,b+.068,.816),4.7
 if file=='shuffle':
  z=smooth((t-.12)/.62)
  return 11+56*smooth(t),2.09-.79*z,(u,b,.889+.425*z),4.3-2.4*z
 return 41.-68*smooth(t),1.99,(u,b,.805),5.3
