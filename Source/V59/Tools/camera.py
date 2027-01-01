"""Two continuous lenses looking from the audience side. No cuts or pose changes."""
def ease(x):
 x=min(1.,max(0.,x));return x*x*(3-2*x)
def pathcam(arr,sig):
 n=int(math.ceil(sig*3));k=np.exp(-.5*(np.arange(-n,n+1)/sig)**2)
 k/=k.sum()
 return np.array([np.convolve(np.pad(v,(n,n),mode='edge'),k,'valid') for v in np.array(arr).T]).T
def prepare(meta,scan):
 r=np.array(meta['root'])
 n=len(r)
 if scan:
  # Head-bone reference, independent of gaze direction and eyelid shape.
  a=np.array([scan[str(first+i)]['focus']for i in range(n)])
 else:
  a=r+np.array([[.0,-.067,1.52]])
  for i,e in enumerate(meta['notes']):
   a[i,0]+=.09*math.sin(meta['yaw'][i]+radians(e['head_deg'][0]))
   a[i,1]+=meta['chest'][i][1][2]*.37
 return pathcam(r,7.),pathcam(a,3.2)
def shot(i,view):
 tr,anchor=paths
 center,head=tr[i],anchor[i]
 home=ease((i-74)/158.)
 wave=ease((i-165)/56.)-ease((i-309)/51.)
 bowcam=ease((i-326)/39.)-ease((i-386)/45.)
 near=ease((i-397)/114.)
 # Perspective projection keeps the forward travel visible even when following the turn.
 if view=='full':
  eye=np.array([0.,-5.0,1.215])
  target=np.array([center[0]-.060*(1-home)+.062*wave,center[1],.836-.012*home+.067*wave])
  scale=2.225-.263*home+.126*wave
 else:
  eye=np.array([0.,-5.,1.51])
  target=head.copy()
  # Leave space behind the bob as it swings into the camera-right edge during the turn.
  side_space=ease((i-407)/26.)-ease((i-463)/24.)
  target[0]+=-.015*(1-home)+.043*wave-.008*near+.028*side_space
  target[2]-=.042+.022*(1.-home)+.009*wave+.020*bowcam
  scale=.623-.116*home+.146*wave+.081*bowcam-.058*near
 pos=Vector(eye);dest=Vector(target)
 q=(dest-pos).to_track_quat('-Z','Y')
 return pos,q,36.*(dest-pos).length/scale
def place(o,i,view):
 pos,q,lens=shot(i,view)
 o.data.type='PERSP';o.data.sensor_fit='VERTICAL';o.data.sensor_height=36.;o.data.lens=lens
 o.data.shift_x=o.data.shift_y=0
 o.data.dof.use_dof=False
 o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.location=pos
