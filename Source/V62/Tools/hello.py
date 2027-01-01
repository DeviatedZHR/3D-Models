"""One continuously breathing greeting. The eye attends first and the neck follows."""
def install_hello():
 sample(354)
 from mathutils import Quaternion as Q
 n=384;u=np.arange(n)*2*pi/n
 A=src.pose.bones
 def frame(b):return A[b].bone.matrix_local.to_quaternion()
 def local(b,q):
  r=frame(b);return r.inverted()@q@r
 def net(b,q):
  r=frame(b);return r@q@r.inverted()
 def E(p,t,y):return Euler(tuple(map(radians,(p,t,y))),'XYZ').to_quaternion()
 def rise(x):
  a=max(0.,min(1.,x));return a**3*(10.+a*(6.*a-15.))
 def pulse(i,a,b,c,d):return rise((i-a)/(b-a))-rise((i-c)/(d-c))
 # Angles in the observer frame. Vertical is positive below the horizon.
 cues=[(0,17.,6.,'listen'),(17,19.,5.6,'consider'),(33,3.,-.4,'notice'),(42,-2.,-.75,'recognize'),
 (65,-1.25,-.3,'look'),(92,1.,-1.,'meet'),(137,.25,-1.6,'meet'),(152,-8.,-3.4,'hand'),
 (165,1.2,-1.2,'meet'),(210,2.3,1.5,'settle'),(222,-20.,4.8,'hear'),(239,-26.,.6,'listen'),
 (255,1.,.3,'yes'),(280,1.2,-.8,'meet'),(307,2.,.9,'meet'),(330,13.,7.,'consider'),(351,17.,6.,'listen')]
 aims=[];labels=[]
 for i in range(n):
  j=max(k for k,v in enumerate(cues)if v[0]<=i);v=cues[j];a=np.array(cues[(j-1)%len(cues)][1:3]);b=np.array(v[1:3])
  aims.append(a+(b-a)*rise((i-v[0])/(3.3+.037*np.linalg.norm(b-a))))
  labels.append(v[-1])
 aims=np.asarray(aims)
 def follow(seq,w,lag):
  a=seq[0];vel=0.;out=[]
  for i in range(-96,n):
   for j in range(5):
    vel+=(w*w*(seq[(i-lag)%n]-a)-1.74*w*vel)/120.;a+=vel/120.
   if i>=0:out.append(a)
  return np.array(out)
 yaw=follow(aims[:,0],10.6,3);down=follow(aims[:,1],9.4,3);body=follow(aims[:,0],5.81,8)
 curves=stance62(n);loc=curves.pop('location');route=curves.pop('carrier');curves.update(wave62(n))
 blinks=[(30,32.3,33.4,37.3,1.),(83.7,86.2,87.,92.,.99),(156,158.8,159.55,163.96,.979),
 (216,218.7,220.1,224.5,.994),(258,262.,268.,274.,1.),(327,329.3,330.2,334.6,1.),(364,366,366.4,370.6,.65)]
 notes=[];faces=[]
 for i,t in enumerate(u):
  def c(*v):return pulse(i,*v)
  breath=sin(4*t+.19*sin(2*t)+.23)+.16*sin(7*t-.62)
  sway=.73*sin(2*t+.48)+.34*cos(3*t-.32)
  notice=c(32,42,49,75);warm=c(46,77,110,141);greet=c(71,108,178,222);salute=c(111,125,147,181)
  catch=c(207,233,247,266);nod=c(252,264,268,282);returning=c(269,289,306,348)
  smile=.118+.017*breath+.28*warm+.35*greet+.15*salute+.034*catch+.58*c(245,268,279,316)+.074*returning
  joy=.019+.096*warm+.119*greet+.088*salute+.26*c(248,264,275,313)
  surprised=.164*notice+.06*catch
  trunk=E(.84-.78*breath-.97*notice+.95*warm+.39*greet+.99*catch+3.4*nod+.56*returning,
          .59*sway-.57*warm+1.64*greet-1.18*catch+.34*returning,.185*body[i]+.76*sway-2.36*greet)
  pel=net('上半身',Q(curves['上半身'][i]))
  for k,weight in [('上半身1',.46),('上半身2',.54)]:
   q=Q().slerp(trunk,weight)
   if k=='上半身1':q=pel.inverted()@q
   curves.setdefault(k,[]).append(tuple(local(k,q).normalized()))
  turn=31.*math.tanh(.84*yaw[i]/31.)+.75*sin(3*t-.34)+.48*sway-1.85*salute
  pitch=.55*down[i]+.62-.48*breath-3.75*notice+2.85*warm-.9*greet+1.5*catch+9.2*nod-.6*returning
  tilt=1.46*sway-.52*breath-1.94*notice-6.16*warm+4.86*greet+1.41*salute-6.94*catch+3.42*returning
  rel=trunk.inverted()@E(pitch,tilt,turn)
  for k,w in [('首',.41),('頭',.59)]:
   curves.setdefault(k,[]).append(tuple(local(k,Q().slerp(rel,w)).normalized()))
  shut=max(q*c(a,b,h,d)for a,b,h,d,q in blinks)
  lid=.083+.014*breath-.061*notice+.061*warm+.041*greet+.081*salute-.033*catch+.064*returning
  bl=shut+(1-shut)*lid
  ex=.88*math.tanh((aims[i,0]-turn)/16.)*(1-shut)**2
  ey=(.66*math.tanh((pitch-aims[i,1])/14.)-.059)*(1-shut)**2
  # A quiet intake of breath and a very short, silent greeting.
  oh=.232*c(33,45,52,69)+.097*c(119,127,131,139)
  ee=.21*c(96,103,107,118)+.073*c(222,234,240,257)
  aa=.26*c(109,117,121,129)+.083*c(271,280,283,292)
  faces.append(dict(Blink=bl,LidArc=1-abs(2*bl-1),HappyLid=bl*(.13+.16*warm+.21*greet+.55*c(248,264,273,292)),
     Smile=smile,Joy=joy,Doubt=.103*catch,Focus=.043*(1-greet),Surprise=surprised,Aa=aa,Ee=ee,Oh=oh,
     LookLeft=max(0.,-ex),LookRight=max(0.,ex),LookDown=max(0.,-ey),LookUp=max(0.,ey)))
  notes.append(dict(f=first+i,attention=labels[i],aim_deg=aims[i].tolist(),head_deg=[turn,pitch,tilt],eyes=[ex,ey],smile=smile,blink=bl,breath=breath))
 strip_action(carrier,'X1 · 交替支撑',dict(location=route,rotation_euler=np.zeros((n,3))),first)
 d={A[k].path_from_id('rotation_quaternion'):v for k,v in curves.items()};d[A['全ての親'].path_from_id('location')]=loc
 strip_action(src,'X1 · 看见你 / 动捕与支撑',d,first)
 for code in ['0010','0012','0422','0423']:
  keys=obj(code).data.shape_keys
  strip_action(keys,'X1 · 神态 / '+code,{keys.key_blocks[k].path_from_id('value'):[[row[k]]for row in faces]for k in faces[0]if k in keys.key_blocks},first)
 update()
 return dict(count=n,start=first,end=first+n-1,notes=notes,events=dict(notice=33,smile=57,greet=105,wave=144,listen=222,nod=264,relax=312),source=json.loads((base/'Tools/wave62.json').read_bytes()),fps=24,title='看见你')
