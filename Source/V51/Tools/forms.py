"""V51. Surface fitting in the shared rest frame. All distances in mm in this module."""
from pathlib import Path
import numpy as np, json, hashlib
from scipy.interpolate import PchipInterpolator as PCH
D=Path(__file__).resolve().parents[1]
A=D/'Audit'
def read(p):return json.loads(p.read_bytes())
def write(p,o):p.write_text(json.dumps(o,indent=1,ensure_ascii=False),encoding='utf8')
def ramp(x,a,b):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def bell(t,m,w):return np.exp(-((t-m)/w)**2)
def curve(t,x,v):
 return PCH(x,v)(np.clip(t,x[0],x[-1]))
def length(a):return np.linalg.norm(a,axis=-1)
def field(q,k):
 # The driving surface is the user's original body. No reference vertices or skin weights are transferred.
 if k=='O':return q.copy()
 j='ABC'.index(k);pick=lambda a,b,c:(a,b,c)[j]
 x,y,z=q.T;u=np.abs(x);sign=np.sign(x)
 # Regional landmarks. The left and right sides share the same analytic warp.
 hip=pick(16.,52.,31.); shoulder=pick(4.4,8.25,12.6); lift=pick(4.,12.,9.)
 knee=pick(2.,5.,-6.); mass=pick(.42,.94,1.44)
 h=curve(z,[0,135,345,554,740,895,970,1125,1245,1329,1386,1600],
         [0,0,knee*.40,knee,hip*.52,hip,hip*.96,hip*.68,lift*1.15,lift,0,0])
 # Sculpt the rib cage, abdomen, scapulae and shoulder sockets independently of the pelvis.
 knots=[765,820,895,960,1015,1065,1125,1170,1215,1250,1295,1330,1355,1386]
 wx=curve(z,knots,[0,1,2,4,7,12,15,15,14,12,10,8.5,5,0])*mass
 rad=curve(z,knots,[149,148,145,130,102,85,70,78,85,92,97,103,101,65])
 dx=wx*np.tanh(u/rad*.83)/np.tanh(.83)
 # Broad anterior and posterior support, rounded transitions into the lateral planes.
 front=curve(z,knots,[0,1,4,6,8,8,10,12,17,21,14,7,3,0])*mass
 back=curve(z,knots,[0,2,5,7,10,15,18,14,10,6,5,4,2,0])*mass
 mid=curve(z,knots,[-11,-7,-1,-7,-17,-27,-32,-19,-10,-6,-3,5,7,10])
 depth=curve(z,knots,[78,74,81,83,70,61,53,62,77,85,81,71,57,41])
 f=(y-mid)/depth
 dy=np.tanh(f*.95)/np.tanh(.95)*np.where(f>=0,back,front)
 dy-=mass*(4.8*bell(u,42,35)*bell(z,1233,55)*ramp(-f,.32,.94)+2.8*bell(z,1050,65)*ramp(-f,.30,1.))
 dy+=mass*(3.0*bell(u,55,35)*bell(z,1280,67)*ramp(f,.30,.93)+4.3*bell(u,66,55)*bell(z,915,50)*ramp(f,.17,.85))
 # Arm domain is continuous across the 32-edge shoulder join. No scaling of fingers.
 ax=u-100.5;az=z-1328.6; t=.677*ax-.736*az; n=.736*ax+.677*az
 arm=ramp(u,80,135)*ramp(u+.58*(z-1328.6),39,89)*ramp(z,785,935)*ramp(z,1390,1352)
 arm=np.maximum(arm,ramp(u,334,392)*ramp(z,770,851)*ramp(z,1390,1352))
 arm*=1-ramp(y,80,148)
 arm=np.maximum(arm,ramp(u,80,100)*ramp(z,1280,1325)*ramp(z,1386,1350))
 radius=curve(t,[-75,0,44,89,140,200,244,285,320,360,392,620],[0,.08,.15,.20,.185,.14,.11,.15,.13,.05,0,0])*mass
 nscale=(n+6*ramp(t,10,115))*radius
 stretch=pick(1.5,5.,3.)*ramp(t,10,395)
 offx=shoulder+.736*nscale+.677*stretch
 offz=lift+.677*nscale-.736*stretch
 offy=(y-24)*radius-3.0*mass*bell(t,16,85)
 dx+=arm*(offx-dx)
 dy+=arm*(offy-dy)
 h+=arm*(offz-h)
 # Thigh and shin: smooth the sharp lateral change at the knee without shrinking the joint.
 c=curve(z,[125,200,300,420,475,510,535,555,575,620,695,775,850,910],[84,86,82,79,76,74,66,63,64,69,76,81,80,79])
 cy=curve(z,[120,205,300,415,478,510,535,555,580,650,735,820,898],[24,26,29,29,21,11,2,-6,-11,-16,-17,-10,-3])
 leg=ramp(z,931,805)*ramp(z,135,238)*(1-arm)
 # Keep the original shoes, spread upper legs only to account for added radial volume.
 jx=curve(z,[138,250,375,445,490,530,556,580,614,650,705,788,835,905],
         [0,-2,-1,0,1,5,10,9,6,3,1,0,0,0])*pick(.62,1.,.9)
 jy=curve(z,[138,315,438,487,515,552,600,670,810,905],[0,-2,-3,-4,-2,2,2,1,2,0])*pick(.52,.90,1.)
 sx=curve(z,[135,220,335,416,472,524,555,600,675,756,820,893],
      pick([0,.01,.015,.005,-.005,.018,.04,.018,0,-.026,-.026,0],
           [0,.03,.045,.055,.028,.048,.065,.045,-.012,-.045,-.032,0],
           [0,.115,.14,.174,.137,.105,.115,.14,.14,.085,.074,0]))
 sy=curve(z,[135,220,335,416,472,524,555,600,675,756,820,893],
      pick([0,.015,.016,.012,.006,0,.01,.01,0,0,0,0],
           [0,.05,.068,.055,.035,.03,.016,.02,.025,.006,.014,0],
           [0,.12,.13,.15,.13,.075,.075,.105,.135,.14,.11,0]))
 vx=(u-c)*sx+jx+pick(0.,1.1,5.9)*bell(z,766,125)
 vy=(y-cy)*sy+jy+mass*3.7*bell(z,412,59)*ramp(y,18,69)
 # Fair the inherited shin profile on the three anterior rings at the sock transition.
 # Front vertices move along the sagittal axis, leaving the joint line and the back of the calf alone.
 shin=curve(z,[410,432,448,464,478,493,508,522,534,552,580],
            [0,.4,0,-.5,.35,-8.20,1.30,.5,-.12,0,0])
 vy+=shin*ramp(cy-y,6,43)
 # Maintain a smooth midline and restrict extension of accessories outside the leg.
 vx*=ramp(u,0,29)
 forwear=1-ramp(u,150,275)
 dx+=leg*(vx*forwear-dx);dy+=leg*(vy*forwear-dy)
 # Suppress the local leg term above the instep for fixed boot anchor points.
 fixed=ramp(z,135,168)*ramp(z,1386,1360)
 delta=np.column_stack((sign*dx,dy,h))
 delta*=fixed[:,None]
 return q+delta

def area(q,f):
 a,b,c=q[f].transpose(1,0,2);return np.cross(b-a,c-a)
def vol(q,f):
 a,b,c=q[f].transpose(1,0,2)
 return float(np.sum(a*np.cross(b,c))/6e6)
def measure(q,f,r,z,reg):
 t=q[f];m=np.all(np.isin(r[f],reg),axis=1)
 t=t[m&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>z)]
 a=t.reshape(-1,3);b=np.roll(t,-1,axis=1).reshape(-1,3)
 mask=(a[:,2]<=z)&(b[:,2]>z)
 v=a[mask]+((z-a[mask,2])/(b[mask,2]-a[mask,2]))[:,None]*(b[mask]-a[mask])
 return np.round(np.ptp(v,axis=0)[:2],2).tolist()
def main():
 src=np.load(A/'master-rest.npz');game=np.load(A/'game-rest.npz');g1=np.load(A/'g1-rest.npz')
 q=src['q'].astype(float)*1e3;f=game['tri'];r=game['r']
 assert np.array_equal(src['q'],game['q']) and np.array_equal(src['q'],g1['q'])
 bones=read(A/'bones.json');p=np.array([a['head'] for a in bones])
 a0=area(q,f);v0=vol(q,f)
 out={};data={}
 for k in 'OABC':
  deformed=field(q,k); verts=(deformed*.001).astype('f'); data[k]=verts
  s=verts.astype(float)*1000
  aa=area(s,f);ap=length(aa)/np.maximum(length(a0),1e-12);dot=(a0*aa).sum(1)
  b=field(p,k)
  landmarks=field(np.column_stack([np.zeros(5),np.zeros(5),[1240,1125,942,744,416]]),k)[:,2]
  parts=[(n,measure(s,f,r,z,reg))for n,z,reg in zip(['rib','waist','pelvis','thigh','calf'],landmarks,[[1,2],[2],[2,3],[10],[12]])]
  out[k]=dict(section=dict(parts),level=np.round(landmarks,2).tolist(),shoulder_span=round(float(b[37,0]*2),2),hip_z=round(float(b[101,2]),2),knee_z=round(float(b[103,2]),2),volume_rel=round(100*(vol(s,f)/v0-1),3),delta_max_mm=round(float(length(s-q).max()),3),area_ratio=np.round(np.percentile(ap,[0,1,50,99,100]),4).tolist(),turned=int((dot<=0).sum()),neck_mm=float(length((s-q)[q[:,2]>=1386]).max()),foot_mm=float(length((s-q)[q[:,2]<=135]).max()))
  data['guide_'+k]=b
  print(k,out[k])
 write(A/'dimensions.json',out)
 np.savez_compressed(A/'shapes.npz',**data)
if __name__=='__main__':main()
