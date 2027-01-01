"""V52.8. Rebuild curved geometry on the V52.7 R2 topology. x,D=-y,z in mm."""
import numpy as np
from math import radians,tan
# nominal back inclination, crown micro-camber, upper hoop travel profile
CURVES={1:(43.6,.75,.66,.0085),2:(49.1,1.05,.69,.0138),3:(37.,.22,.693,.0061)}
# Front wing lift in depth, rail lift, relief of crest, lower ear relief
RELIEF={0:(0.,0.,0.,0.),1:(2.48,.82,.16,.40),2:(5.34,1.55,.37,.84),3:(7.65,2.42,.64,1.34)}
def ss(a):
 t=np.clip(a,0.,1.);return t*t*(3-2*t)
def labels(m):
 tag=np.empty(len(m.vertices),dtype=int)
 for f in m.polygons:tag[list(f.vertices)]=m.attributes['H21_part'].data[f.index].value
 return tag
def make(q,label,c=2,j=0):
 p=q.copy();x,y,z=q.T;u=np.abs(x)
 deg,camber,k,beta=CURVES[c];slope=tan(radians(deg))
 wing,rim,crest,ear=RELIEF[j]
 # Keep all recorded vertices of the central arch, socket, and pendant untouched.
 # Smooth the upper sector over the two pin seats, preserving the lower return.
 for part in [1,2]:
  rows=np.where(label==part)[0].reshape(-1,160)
  h=z[rows[0]]-1316.58
  dst=129.83-k*h-beta*h**2
  if part==1:dst+=1.19
  # Nest the upper rail under the crown at their junction.
  dst-=ss((h-9)/14)*[0,2.0,.5,2.75][c]*np.exp(-(x[rows[0]]/15)**4)
  move=(dst-y[rows[0]])*ss((h-5)/17)
  move=np.maximum(move,-.60)
  for n,ids in enumerate(rows):
   dz=z[ids]-1316.58
   if part==1:
    amp=[1,1,.88,.36,.12,.04,.04,1][n]
    p[ids,1]+=move*amp
   else:
    # Each strip retains its own edge roll, dark groove, and rounded reverse.
    amp=[1,1,1,1,.955,.883,.87,.86,.855,.846,.837,.78,.762,.753,.747][n]
    lift=[0,.65,.83,.93,.99,1,1,.89,.89,.98,1,.99,.89,.71,0][n]
    p[ids,1]+=move*amp+rim*lift*(.23+.77*ss((dz+35)/18))
 # One plane on the back, a separate raised facet on the front. Translate
 # the old engraving using the crest rather than treating it as a second plate.
 spine=np.where(label==4)[0].reshape(-1,9)
 engr=np.where(label==13)[0].reshape(-1,9)
 zbase=z[spine[0,0]]; span=z[spine[-1,0]]-zbase
 def back(zv):
  t=np.clip((zv-zbase)/span,0,1)
  return 126.64-(zv-zbase)*slope+camber*4*t*(1-t)
 for i,row in enumerate(spine):
  h=(z[row[0]]-zbase)/span
  fac=[.98,1.,1.,1.,1.,1.,.95,.90,.72,.05][i]
  rise=crest*fac*ss(h/.4)
  depth=np.array([6.13,6.90,10.38,10.5,10.32,6.9,6.13,0.,0.])
  depth[:7]*=fac
  depth[:7]+=rise*np.array([.1,.28,.98,1,.98,.28,.10])
  if i in (0,1):depth[:7]+=(y[row[:7]]-y[row[7]]-depth[:7])*(1 if i==0 else .4)
  p[row,1]=back(z[row])+depth
  p[engr[i],1]+=p[row[3],1]-y[row[3]]
 # Side spurs follow the back of the badge, but with a faceted front.
 for part in (5,9):
  rows=np.where(label==part)[0].reshape(-1,9)
  for r,row in enumerate(rows):
   # Ease the flare out to the tips. The tips ride proud of the rail.
   l=r/(len(rows)-1)
   shift=np.interp(z[row],z[spine[:,0]],p[spine[:,7],1]-y[spine[:,7]])
   p[row,1]+=shift*(1-.16*l)+crest*(1-l)*np.array([.28,.48,.94,1,.94,.58,.35,0,0])
 # Cast side wings; distribute thickness to the raised outer face only.
 for part in [6,10]:
  rows=np.where(label==part)[0].reshape(-1,9)
  for n,row in enumerate(rows):
   w=[.0,.16,.41,.58,.75,.84,.93,1.,1.,1.,.80,.42,.08][n]
   p[row,1]+=wing*w*np.array([.65,.84,.98,1.,.98,.83,.61,0.,0.])
 # Relief on the lower paired curls and their caps, away from the silk.
 for part in [8,12]:
  ids=np.where(label==part)[0];xx,dd,zz=q[ids].T
  mask=ss((dd+.40*(zz-1281)-140)/5)*ss((abs(xx)-24)/9)
  p[ids,1]+=ear*mask
 return p
def dress(ob,c,j):
 me=ob.data;v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
 tag=labels(me);q=v*[1000,-1000,1000];p=make(q,tag,c,j)
 assert np.all(np.isfinite(p)) and np.array_equal(q[:,[0,2]],p[:,[0,2]])
 assert np.array_equal(q[(tag==0)|(tag==3)],p[(tag==0)|(tag==3)])
 me.vertices.foreach_set('co',np.asarray(p*[.001,-.001,.001],'f').ravel());me.update()
 return dict(curve=c,relief=j,tip_d_mm=round(float(p[tag==4][p[tag==4,2].argmax(),1]),4),max_shift_mm=round(float(abs(q-p).max()),4))
