from base import *
from scipy.spatial.transform import Rotation as Rot
def stats(c,label):
 a=motion(c);n=len(a);b=np.load(P/'ik'/f'{c}_{label}.npz')['anim']
 result=[];joints=[]
 for i in range(156):
  par=gl.rig[i]['parent']
  if par is None or par<0:continue
  def rel(m):
   r=Rot.from_quat(m[:,par,:4]).inv()
   return r*Rot.from_quat(m[:,i,:4]),r.apply((m[:,i,4:].astype(float)-m[:,par,4:].astype(float))*1000)
  p,x=rel(a);q,y=rel(b)
  ang=np.rad2deg((p.inv()*q).magnitude()).max()
  if i not in [37,39,41,64,66,68]:assert ang<.0001,(i,ang)
  assert norm(y-x,axis=1).max()<.001
  if i in [37,39,41,64,66,68]:
   joints.append(dict(clip=c,stage=label,bone=i,name=gl.rig[i]['name'],local_change_deg=ang,max_offset_error_mm=norm(y-x,axis=1).max()))
 for side in (0,1):
  for bone,j in [('elbow',39+side*27),('wrist',41+side*27)]:
   for lo,hi in [(1,n)]+([(9,17)]if c=='rise'else[(15,23),(60,68),(113,121)]):
    d=dict(clip=c,stage=label,side='LR'[side],joint=bone,lo=lo,hi=hi)
    A,B=[z[lo-1:hi,j,4:].astype(float)*1e3 for z in (a,b)]
    va,vb=[np.diff(x,axis=0) for x in [A,B]]
    sa,sb=norm(va,axis=1),norm(vb,axis=1)
    d.update(shift_mm=norm(A-B,axis=1).max(),d1_mm=norm(va-vb,axis=1).max(),d2_mm=norm(np.diff(va-vb,axis=0),axis=1).max(),path_ratio=sb.sum()/sa.sum(),span_ratio=norm(np.ptp(B,axis=0))/norm(np.ptp(A,axis=0)),peak_in=sa.argmax()+lo,peak_out=sb.argmax()+lo,delta=sb.argmax()-sa.argmax(),corr=np.corrcoef(sa,sb)[0,1],peak_speed_ratio=sb.max()/sa.max(),speed_error_rms_mm_s=24*np.sqrt(np.mean((sb-sa)**2)))
    result.append(d)
    if lo==1 or (c=='rise'and side==0):
     print(c,label,d['side'],bone,lo,*[round(float(k),3)for k in list(d.values())[6:]])
 return result,joints
if __name__=='__main__':
 rows=[];js=[]
 for c in lengths:
  for label in ['C','C1']:
   if not (P/'ik'/f'{c}_{label}.npz').exists():continue
   r,j=stats(c,label);rows+=r;js+=j
 if '--save'in sys.argv:
  csvout(P/'metrics/timing.csv',rows);csvout(P/'metrics/joints.csv',js)
