"""One continuous clock. World target -> coordinated eye, neck, head and trunk layers.
The attention events are direction for a performance, never corrective cloth curves.
"""
import numpy as np
FPS=24
N=528
AUDIENCE=np.array([0.,-5.0,1.51])
def soft(x):
 t=min(1.,max(0.,float(x)))
 return t*t*t*(10.+t*(6.*t-15.))
def relax(v,a,b,t):
 return soft((t-a)/(b-a))*v
def follow(values,w,lag=0):
 out=[];x=float(values[0]);v=0.
 for i in range(len(values)):
  g=float(values[max(0,i-lag)])
  for u in range(4):
   v+=(w*w*(g-x)-1.93*w*v)/96.
   x+=v/96.
  out.append(x)
 return np.array(out)
def burst(i,start,attack,hold,release):
 return soft((i-start)/attack)-soft((i-start-attack-hold)/release)
def sequence(d,gait,load,A,names,idle,local,rot):
 Q=Quaternion;y=Vector((0,1,0))
 def net(p,n):return rot(n)@p[n]@rot(n).inverted()
 # Standard action deck. Only event times and attention targets vary.
 alt='alternate' in args
 arrival=84 if not alt else 68
 wave=190 if not alt else 159
 bow=334 if not alt else 253
 endwave=wave+158 if not alt else wave+90
 u=dict(np.load(base/'Tools/upper.npz'))
 idx=np.clip(np.arange(N)-arrival,0,len(gait)-1)
 origin=d['root'][-1];h0=d['yaw'][-1]
 route=d['root'][idx].copy()
 route[:,:2]=(route[:,:2]-origin[:2])@np.array([[cos(h0),-sin(h0)],[sin(h0),cos(h0)]])
 yaw=d['yaw'][idx]-h0
 # Gaze gestures defined relative to the observer, plus a check of the path.
 # All follow the actual displacement. Positive yaw turns towards positive X.
 notify=45 if not alt else 31
 glance=422 if not alt else 194
 cues=[(0,0.,0.,'garden'),(26,-5.,2.,'near'),(notify,0.,0.,'guest'),
       (arrival+18,6.,6.,'path'),(arrival+57,0.,0.,'guest'),
       (wave+47,10.,1.,'wave'),(wave+55,0.,0.,'guest'),
       (bow+32,0.,8.,'lower'),(bow+62,0.,0.,'guest'),
       (glance,-24.,-4.,'side'),(glance+39,0.,0.,'guest'),(N-27,3.,1.,'listen')]
 if alt:cues += [(385,18.,-3.,'side'),(431,0.,0.,'guest')]
 cues=sorted(cues)
 def point(row,t):
  _,u0,v0,state=row
  diff=AUDIENCE-route[t]-np.array([0.,0.,1.513])
  a=atan2(diff[0],-diff[1])-float(yaw[t])
  b=atan2(-diff[2],np.linalg.norm(diff[:2]))
  if state in ('garden','near'):a,b=radians(5.),radians(5.)
  elif state=='path':a,b=radians(2.),radians(2.)
  return np.array([a+radians(u0),b+radians(v0)])
 aims=[];labels=[]
 for t in range(N):
  j=max(j for j,c in enumerate(cues) if t>=c[0])
  a=point(cues[max(0,j-1)],t)
  b=point(cues[j],t)
  weight=soft((t-cues[j][0])/3.2)
  aims.append((1-weight)*a+weight*b);labels.append(cues[j][-1])
 aim=np.array(aims)
 hy=follow(aim[:,0],10.6,3);hp=follow(aim[:,1],9.6,3)
 ty=follow(aim[:,0],6.1,7)
 # Different rhythms for body and gaze. Stance and breathing remain live in every gesture.
 breath=np.array([sin(2*pi*i/101.+.24*sin(i*.031))+.18*sin(2*pi*i/54.-.72) for i in range(N)])
 sway=follow([.38*sin(i*.046-.7)+.63*sin(i*.029+.2)+.52*burst(i,arrival-27,15,5,21)-.52*burst(i,wave+10,32,45,46) for i in range(N)],8.)
 # Keep the ocular closure common to all eyelid meshes. The happy arc rises after closure.
 blinks=[(14,2.6,.9,4.,.95),(96,2.5,.8,4.3,1.),(151,2.,.5,3.5,.96),
         (214,2.6,.95,4.,1.),(276,3.8,6.8,6.,1.),(bow+35,4.8,17.7,6.3,1.),
         (409,2.6,1.,4.,1.),(458,2.5,.55,4.0,1.),(504,3.,1.5,4.,.99)]
 if alt:blinks=[(a*.96,b,c,d,e) for a,b,c,d,e in blinks]
 poses=[];face=[];notes=[]
 for i,k in enumerate(idx):
  p=gait[k].copy()
  stride=burst(i,arrival-3,18,110,24)
  greeting=burst(i,wave,13,endwave-wave-30,17)
  boww=burst(i,bow,22,65,23)
  m=int(np.clip(i-wave,0,157));b=int(np.clip(158+i-bow,158,268))
  lifting=burst(i,wave-7,27,100,35)
  warm=burst(i,notify+9,30,52,38)
  hello=burst(i,wave-30,46,128,39)
  delight=burst(i,wave+64,19,18,32)
  listen=burst(i,glance+2,16,17,21)
  back=burst(i,glance+38,22,18,40)
  surprise=burst(i,notify+3,9,9,19)
  lean=.37*boww
  for n,arr in u.items():
   if n.startswith('左'):p[n]=p[n].slerp(Q(arr[m]),greeting)
   if n in ['上半身1','上半身2']:
    p[n]=p[n].slerp(Q(arr[m]),greeting*.24)
    p[n]=p[n].slerp(Q(arr[b]),lean)
   elif n[0] in '左右':
    p[n]=p[n].slerp(Q(arr[b]),.41*boww)
  # Independent shoulder, arm and finger relaxation. Feet stay on the fitted plate.
  inh=breath[i];sid=sway[i]
  air=(1.-.68*stride)
  for sign,side in ((1,'左'),(-1,'右')):
   w=air*(1.-greeting if sign>0 else 1.)*(1.-.70*boww)
   for n,rv in [('肩',(.32*inh,-sign*(.47*inh+.25*sid),.14*sid)),('腕',(.99*inh+.5*sid,-sign*(.4*sid+.38*inh),.39*sid)),('ひじ',(-1.24*inh-.7*sid,0.,0.)),('手首',(1.1*inh,.98*sid,sign*.79*inh))]:
    key=side+n;p[key]=local(key,Euler(tuple(radians(w*a) for a in rv),'XYZ').to_quaternion())@p[key]
   for f,stem in enumerate('人中薬小'):
    key=side+stem+'指１'
    p[key]=p[key]@Q(x,radians(w*(1.7+.4*f)*sin(.063*i+.31*f+sign)))
  # Distribute a small part of the turn to the chest. Head receives the residual.
  tc=air*.88+.12
  twist=radians(4.6)*math.tanh(float(ty[i])/.56)*tc
  chestroll=radians(1.85*sid-.83*hello+.85*listen)*air
  pitch=radians(-.9*inh+.50*sid-1.0*surprise+.92*back)*air
  for n,a in [('上半身1',.42),('上半身2',.58)]:
   p[n]=local(n,Euler((pitch*a,chestroll*a,twist*a),'XYZ').to_quaternion())@p[n]
  chest=net(p,'上半身')@net(p,'上半身1')@net(p,'上半身2')
  cg=chest.to_euler('XYZ')
  captured=Matrix(d['head'][k]).to_euler('XYZ')
  # Keep some measured head bounce. Avoid double-counting camera compensation.
  gaze=hy[i]
  turn=radians(44.)*math.tanh(.88*gaze/radians(44.))+.24*captured.z*stride
  turn+=radians(1.8*sin(.030*i)*air+.6*sid)
  nod=burst(i,wave+7,8,1,12)+.62*burst(i,glance+46,8,1,11)
  bowAim=(net({'首':Q(u['首'][b])},'首')@net({'頭':Q(u['頭'][b])},'頭')).to_euler().x
  down=.65*hp[i]+.20*captured.x*stride+radians(1.3+.55*inh-2.5*surprise+4.0*nod+1.45*delight-1.6*listen)
  down+=boww*(.42*bowAim+.9*cg.x)
  roll=radians(1.55*sid-4.9*warm+4.7*hello+2.45*delight-6.4*listen+3.6*back+.64*inh)+.27*stride*captured.y
  head=Euler((down,roll,turn),'XYZ').to_quaternion()
  rel=chest.inverted()@head
  for n,a in [('首',.38),('頭',.62)]:p[n]=local(n,Q().slerp(rel,a))
  # Aim of the eye is a bounded, fast residual. Positive X moves to the right in camera space.
  ex=.81*math.tanh((aim[i,0]-turn)/.26)
  ey=.55*math.tanh((down-aim[i,1])/.24)-.078
  ex+=.045*burst(i,66,2,10,3)-.055*burst(i,196,3,17,2)-.052*burst(i,303,2,13,4)+.05*burst(i,489,2,9,3)
  eyeClose=max(e*burst(i,a,b0,c,r)for a,b0,c,r,e in blinks)
  smile=.099+.03*inh+.26*warm+.35*hello+.20*delight+.28*boww+.21*listen+.36*back+.12*soft((i-450)/38)
  joy=.016+.064*warm+.17*hello+.187*delight+.10*boww+.105*back+.026*sin(i*.075)**2
  softlid=max(0.,.110+.051*hello+.105*delight+.031*listen-.084*surprise+.026*warm+.034*back)
  bl=eyeClose+(1.-eyeClose)*softlid
  ex*=(1.-eyeClose)**2;ey*=(1.-eyeClose)**2
  face.append(dict(Blink=bl,LidArc=1-abs(2*bl-1),HappyLid=bl*(.17+.12*hello+.27*delight+.11*boww+.07*back),Smile=smile,Joy=joy,
      LookLeft=max(0.,-ex),LookRight=max(0.,ex),LookDown=max(0.,-ey),LookUp=max(0.,ey)))
  poses.append(p)
  notes.append(dict(f=first+i,attention=labels[i],aim_deg=np.degrees(aim[i]).round(4).tolist(),head_deg=[round(degrees(a),4) for a in [turn,down,roll]],eyes=[ex,ey],blink=bl,smile=smile,breath=inh,sway=sid))
 return dict(track=('相逢',route,yaw,poses,load[idx]),face=face,notes=notes,events=dict(notice=notify,walk=arrival,wave=wave,release=endwave,bow=bow,side=glance))
