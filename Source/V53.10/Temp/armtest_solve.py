"""Reproduce Tools/arm5310.py weights from W2 captures.
Run from D:/model with python -B V53.10/Temp/armtest_solve.py.
The driver and the arm frames match the pre-adjustment X1 exactly.
"""
from pathlib import Path
import numpy as np,json,sys
R=Path('V53.10')
w=dict(np.load(R/'Temp/rigW2.npz'));a=json.loads((R/'Temp/rigW2.json').read_text('utf8'))
S=np.load('V53.4/Temp/result.npz');X=np.load('V53.3/Temp/refsX.npz');v=w['p'];p=v[0];sel=(abs(p[:,0])>155)&(abs(p[:,0])<=212)&(p[:,2]<=1386)
def edges(f):return np.unique(np.sort(np.c_[f.ravel(),np.roll(f,1,axis=1).ravel()],1),axis=0)
def dist(v,e):return np.linalg.norm(v[:,e[:,0]]-v[:,e[:,1]],axis=-1)
E=edges(S['f']);arm=E[sel[E].all(1)]
raw=np.load('V53.3/ProbeX/raw.npz');q=edges(raw['G']);markers=q[:,0]*10000+q[:,1]
ss=np.sort(S['src'][arm],1);valid=np.isin(ss[:,0]*10000+ss[:,1],markers)&(ss[:,0]>=0);ea=arm[valid]
dm=dist(v,ea);ds=dist(X['v'],ss[valid]);g=(dm[0]>.5)&(ds[0]>.5)
e=ea[g];sref=ss[valid][g]
def strain(v,e):
 d=dist(v,e);return d[1:]/d[0]-1
def group(w,i):
 return [(str(k),round(float(u),3))for k,u in zip(w['gn'],w['W'][i])if u>.0001 and k.startswith('DEF-')]
axis=np.array([a['arm'][n]['axis']for n in a['mapping']]);R0=w['rot']@axis.swapaxes(-1,-2)
W=w['W'][:,[w['gn'].tolist().index(n)if n in w['gn'] else 0 for n in a['mapping']]].astype('d')
W[:,0]=0;grp=list(a['mapping'])
def lbsdelta(t,ix):
 ix=np.where(ix)[0];res=v.copy()
 for b in np.flatnonzero((t[ix]!=0).any(0)):
  ofs=(p[ix]-w['head'][0,b])@R0[0,b]
  target=ofs@R0[:,b].swapaxes(-1,-2)+w['head'][:,b,None]
  res[:,ix]+=target*t[ix,b,None]
 return res
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
u=np.where((abs(p[:,0])>95)&(abs(p[:,0])<275)&(p[:,2]>1100))[0]
S0=S['src']
def adjust(a1=115.,a2=160.,a3=225.,a4=245.,amount=.6):
 t=np.zeros_like(W)
 for side,sign in [('L',1),('R',-1)]:
  refs=[grp.index('DEF-'+k+'.'+side)for k in ['Shoulder','UpperArm_1','UpperArm_2','Forearm_1']]
  ix=u[(p[u,0]*sign>0)&(W[u][:,refs[1:3]].sum(1)>.12)]
  srcw=W[ix];influence=srcw[:,refs[1:3]].sum(1)
  ax=(p[ix,0]*sign-p[ix,2]+1340+108)*.5
  mask=smooth(ax,a1,a2)*smooth(ax,a4,a3)*amount
  mask*=smooth(influence,.12,.56)
  tgt=np.zeros_like(srcw)
  tgt[:,refs[1:3]]=srcw[:,refs[1:3]]/influence[:,None]
  t[ix]=(tgt-srcw)*mask[:,None]
 return t
def delta(point):
 old=np.percentile(abs(strain(v,point)[:10]),95);xls=np.percentile(abs(strain(p2,point)[:10]),95)
 return round(float(old),3),round(float(xls),3)
z=p[:,2]
ee=e[z[e].min(1)>1100]
touch=E[np.isin(E,ee.ravel()).any(1)]
j=E[(z[E].min(1)>1140)&(abs(p[E,0]).min(1)>100)&(abs(p[E,0]).max(1)<245)]
def diag(tt):
 global p2
 p2=lbsdelta(tt,(tt!=0).any(1))
 print('p95 orig-region, upper, all', *[delta(f)for f in [e,ee,j]],'max dev mm',np.max(np.linalg.norm(p2-v,axis=2)).round(3),'F037',np.max(np.linalg.norm(p2[4]-v[4],axis=1)).round(3),'F171',np.max(np.linalg.norm(p2[-1]-v[-1],axis=1)).round(3),'peak strain',round(abs(strain(p2,j)[:10]).max(),2))
from scipy.optimize import minimize
def solve(h=14.,power=4):
 d=adjust(86,129,211,247,1.)
 # Free any over-rigid vertices to absorb arm extension via partial redistribution to adjacent forearm.
 A=(d!=0).any(1)
 move=lbsdelta(d,A)-v
 cap=np.minimum(1.,h/np.maximum(.01,np.linalg.norm(move,axis=2).max(0)))
 cond=A &(np.abs(p[:,0])>108)
 idx=np.where(cond)[0]
 ef=E[cond[E].any(1)]
 ef=ef[dist(v,ef)[0]>1.9]
 l,r=ef.T
 v0=v[1:,l]-v[1:,r]
 ml=move[1:,l];mr=move[1:,r]
 lengths=dist(v,ef)[0]
 norm=np.ones(len(lengths))
 
 def obj(a):
  b=np.zeros(len(p));b[idx]=a
  m=v0+ml*b[l,None]-mr*b[r,None]
  le=np.linalg.norm(m,axis=2)
  res=le/lengths-1.
  wt=np.where(res<0.,.8,1.)*norm
  loss=((res**power+1.5*res**2)*wt).sum()
  g=(power*res**(power-1)+3.*res)*wt/lengths/le
  left=(g*(ml*m).sum(2)).sum(0)
  right=-(g*(mr*m).sum(2)).sum(0)
  grad=np.bincount(l,left,len(p))+np.bincount(r,right,len(p))
  pen=.00045
  return loss+pen*np.sum((a/cap[idx])**2), grad[idx]+pen*2*a/cap[idx]**2
 result=minimize(obj,np.zeros(len(idx)),method='L-BFGS-B',bounds=[(0,t)for t in cap[idx]],jac=True,options={'maxiter':100,'ftol':1e-8})
 b=np.zeros(len(p));b[idx]=result.x
 dt=d*b[:,None]
 diag(dt)
 print('num',sum(b>0),'opt',result.fun,'peak',np.percentile(abs(strain(p2,j)),[95,99,100]).round(3),'peak0',np.percentile(abs(strain(v,j)),[95,99,100]).round(3), 'tests',np.round(np.percentile(abs(strain(p2,ee)),95,axis=1),3))
 return dt

dt=solve(12.)
ix=np.flatnonzero((dt!=0).any(1))
sys.path.insert(0,str(R/'Tools'))
from arm5310 import WEIGHTS
assert set(ix)==set(WEIGHTS)
err=max(abs(float(delta)-WEIGHTS[i].get(name,0.))for i in ix for name,delta in zip(grp,W[i]+dt[i]))
assert err<1e-4,err
stats={}
for name,mm in [('old_bin',e),('upper_arm',ee),('extended',j)]:
 stats[name]=dict(edges=len(mm),before=(np.percentile(abs(strain(v,mm)[:10]),[95,99,100])*100).tolist(),after=(np.percentile(abs(strain(p2,mm)[:10]),[95,99,100])*100).tolist())
print('max_abs_weight_delta',err,'results',stats)
(R/'Temp/armtest_solved.json').write_text(json.dumps(dict(tag='112',shape='W2 neutral and 12 measured poses. Historical F001,F013,F025,F037,F085,F120,F130,F140,F150,F160 for metrics. 88 upper-arm donor edges at 155 < |x| <=212 mm, z>1100. Extended arm zone uses all 759 edges where 100 < |x| <245 and z>1140. Numbers are absolute engineering strain percentiles 95,99,100 in percent.',weights_max_error=err,results=stats),indent=1),'utf8')
