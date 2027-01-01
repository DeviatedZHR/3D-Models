import numpy as np,sys
from mathutils.bvhtree import BVHTree
d=dict(np.load('Temp/skirtdata.npz'))
a=['Drape_946_'+str(i)+'_1' for i in [5,4,1,2]]+['DEF-Spine','DEF-RibCage']
def clamp(w):
 w=np.clip(w,0,1);return w*w*(3-2*w)
def make(n,fyh=123.5,fyl=-123.5,hi=1114,lo=1036,amount=1.0,mode=0):
 p=d[n+'p']; x,y,z=p.T
 b=d[n+'names'].tolist()
 w=d[n+'w']
 W=np.column_stack([w[:,b.index(k)] if k in b else x*0 for k in a])
 scale=W.sum(1)
 fy=clamp((fyh-y)/(fyh-fyl));fx=clamp(.5+x/206)
 r=clamp((hi-z)/(hi-lo))
 mix=np.column_stack((fx*fy,(1-fx)*fy,fx*(1-fy),(1-fx)*(1-fy)))
 W2=W.copy(); W2[:,:4]=mix*r[:,None]
 sr=W[:,5]/(W[:,4]+W[:,5]+1e-8)
 W2[:,4:]=np.column_stack((1-sr,sr))*(1.-r[:,None])
 W2=W+(W2-W)*np.array(amount).reshape(-1,1)
 return W2-W
def predict(n,F,W):
 px=d[n+'p'];M=d[str(F)+'m'][[d['all'].tolist().index(k) for k in a]]
 S=np.matmul(W,M.reshape((len(a),16))).reshape((-1,4,4))
 return d[n+str(F)]+(S[:,:3,:3]@px[:,:,None]).reshape(-1,3)+S[:,:3,-1]*1000
def bvh(n,p):
 f=d[n+'f']
 return p,f,BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
def test(A,B):
 p,f,b=A; q,g,c=B
 raw=b.overlap(c)
 if not raw:return 0
 j=np.asarray(raw,dtype='i')
 if b==c:
  j=j[j[:,0]<j[:,1]]
  x=f[j[:,0]];y=g[j[:,1]]
  j=j[~(x[:,:,None]==y[:,None,:]).any((1,2))]
 if not len(j):return 0
 u=p[f[j[:,0]]];v=q[g[j[:,1]]]
 dif=u[:,:,None,:]-v[:,None,:,:]
 return int(np.count_nonzero((dif*dif).sum(3).min((1,2))>4e-6))
import numpy as np
d=np.load('Temp/skirtdata.npz')
for n,width in [('Cascade',51),]:
 p=d[n+'p'].reshape(2,-1,width,3); height=p.shape[1]; stridex=3;stridey=2
 p=p.reshape(-1,3)
 stridex=.3;stridey=.27
 def rail(a,anchors,tol):
  # Split each parameter interval at its maximum departure over both shells.
  keep=set(anchors)
  def visit(i,j):
   if j<=i+1:return
   l=np.arange(1,j-i).reshape(-1,1,1,1)/(j-i)
   err=np.linalg.norm(a[i+1:j]-(a[i]+(a[j]-a[i])*l),axis=-1).max(axis=(1,2))
   if err.max()<=tol and j-i<=4:return
   k=int(i+1+np.argmax(err)) if err.max()>tol else (i+j)//2
   keep.add(k);visit(i,k);visit(k,j)
  for i,j in zip(sorted(keep),sorted(keep)[1:]):visit(i,j)
  return np.array(sorted(keep))
 cube=p.reshape(2,height,width,3)
 ext=np.stack((p.argmin(0),p.argmax(0))).ravel()
 cols=rail(cube.transpose(2,0,1,3),[0,1,width-1,*(ext%width)],stridex)
 rows=rail(cube.transpose(1,0,2,3),[0,height-2,height-1,*((ext//width)%height)],stridey)
 rows=np.union1d(rows,np.arange(11,26))
 sel=np.arange(len(p)).reshape((2,height,width))[:,rows,:][:,:,cols].ravel()
 top=sel[:len(sel)//2];k=len(top)
 grid=np.arange(k).reshape(len(rows),len(cols))
 faces=[]
 for r in range(len(rows)-1):
  for c in range(len(cols)-1):
   i=int(grid[r,c]);j=i+len(cols)
   faces.extend([[i,j,j+1],[i,j+1,i+1],[k+i,k+i+1,k+j+1],[k+i,k+j+1,k+j]])
 loop=np.concatenate((grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]))
 for i,j in zip(loop,np.roll(loop,-1)):faces.extend([[i,j,j+k],[i,j+k,i+k]])
 wt=d[n+'w'][sel];pts=p[sel];groups=d[n+'names'].tolist()
 mid=(wt[:k]+wt[k:])*.5
 wt=np.concatenate([mid,mid])
 x,y,z=pts.T;rear=groups.index(a[2]);front=groups.index(a[0])
 r=clamp((x-95)/30)*clamp((1115-z)/55)*clamp((z-965)/75)*(-.04)*wt[:,rear]
 wt[:,front]+=r;wt[:,rear]-=r
 d=dict(d)
 d[n+'f']=np.array(faces)
 def move(W,F):
  M=d[str(F)+'m'][[d['all'].tolist().index(k) for k in groups]]
  S=np.matmul(W,M.reshape((len(M),16))).reshape((-1,4,4))
  return (S[:,:3,:3]@pts[:,:,None]).reshape(-1,3)+S[:,:3,-1]*1000
 F=160
 coat=bvh('0940',d['0940'+str(F)]);dd=bvh('Dress',d['Dress'+str(F)]);md=bvh('Middle',d['Middle'+str(F)])
 def calc(W):
  A=bvh(n,move(W,F));return test(A,A),test(A,dd),test(A,coat),test(A,md)
 print('base',calc(wt))

 ori=pts.copy()
 for dx,dy,dz in [(0.,2.,0.),(0.,1.,2.),(0.,1.,3.),(0.,1.5,1.5),(0.,0.,2.),(0.,0.,2.5),(0.,0.,3.5)]:
  print('test',dx,dy,dz)
  for F in [140,145,150,155,157,160,165,169]:
   coat=bvh('0940',d['0940'+str(F)]);dd=bvh('Dress',d['Dress'+str(F)]);md=bvh('Middle',d['Middle'+str(F)])
   pts=ori.copy()
   fac=np.clip((np.arccos((d[str(F)+'m'][d['all'].tolist().index("DEF-Thigh_1.L"),1,1]))/.75),0,1)
   delta=clamp((27-abs((sel//51)%65-16))/14)*fac
   pts[:,2]+=delta*((sel%51==16).astype(float)-(sel%51==15))*dz
   pts[:,1]+=delta*(sel%51==16)*dy
   r=calc(wt)
   if sum(r):print(F,fac,r)

