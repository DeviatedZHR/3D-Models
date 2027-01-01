from kit535 import *
sys.path.insert(0,str(H/'Tools'))
import poses533 as g
import raster533 as ra
ra.R=R/'Review'
w=np.load(U/'film.npy',mmap_mode='r')
rg=np.load(U/'rig.npz');bones=np.load(U/'bones.npz')['M'];ix=rg['idx'];wt=rg['ws']
def mat(f):
 return np.einsum('ij,ijkm->ikm',wt,bones[f,ix,:3,:3])
pc=len(v);sc=pc+len(q)
delta=np.linalg.solve(mat(0),(q-w[0,pc:sc])[...,None])[:,:,0]
def xpose(f):
 return (w[f,pc:sc]+np.einsum('ijk,ik->ij',mat(f),delta)).astype('f')
def cut(labels):return F[np.isin(fl,labels.split())]
short=np.load(U/'shorts.npz')['f']+sc
tf=T+pc;tfw=tf[(body()[T,2]>105).all(1)]
hd=cut(head);cloth=F[~np.isin(fl,['0972','0973'])]
full={'S1':F,'T1':np.vstack([cloth,tfw,short])}
grey={'S1':cut(head+' 0972 0973'),'T1':np.vstack([hd,tf,short]),'X1':T}
anatomy={'S1':cut('0972'),'T1':tf,'X1':T}
colors=np.zeros_like(w[0])
for n in ids:colors[np.flatnonzero(lab==n)]=list(bytes.fromhex(g.style(n)[1]))
groups={};g.head_groups(v,F[fl=='0010'],groups)
for key,group in groups.items():
 idx=np.unique(np.vstack(group));colors[idx]=list(bytes.fromhex(key[1]))
 if key[0]=='Iris':colors[idx]=(g.iris(v[idx])**(1/2.2))*255
colors[pc:sc]=[244,210,206];colors[sc:]=[171,186,217]
def rgba(name,p,t,angle,size,res,center,c=None,aa=2,quality=93):
 # Compact referenced vertices, retaining face winding and split edges.
 r=ra.render(np.asarray(p,'f'),np.asarray(t,'i'),angle,size,*res,center,'wear' if c is not None else 'clay',None if c is None else c[:len(p)],aa=aa)
 ra.save(r,name,quality)
grayC=np.tile(np.array([202,211,223],'f'),(len(w[0]),1))
grayC[np.flatnonzero(lab=='0973')]=[150,167,189];grayC[sc:]=[150,167,189]
def still():
 for n,p in [('T1',w[0]),('S1',original(0)),('X1',q)]:
  for a in range(0,360,45):
   rgba(n+'-g'+str(a),p,grey[n],a,1810,(780,1170),(0,-10,854),grayC if n!='X1' else None)
   if n!='X1':rgba(n+'-c'+str(a),w[171] if n=='T1' else original(171),full[n],a,1810,(686,1152),(0,-10,854))
  for j,(a,s0,ctr)in enumerate([(0,442,(0,-4,761)),(74,442,(0,-4,761)),(180,461,(0,0,730)),(10,479,(0,-7,389)),(0,390,(0,0,1276)),(136,389,(0,0,1262)),(12,456,(0,-7,916)),(78,510,(0,5,1004)),(20,412,(365,-14,967))]):
   t=anatomy[n] if j in [0,1,2,3,4,5,8] or n=='X1' else grey[n]
   rgba(n+'-p'+str(j),p,t,a,s0,(726,620),ctr,grayC if n!='X1' and j in [6,7] else None,aa=2,quality=96)
   if j in [0,1,3,4,6]:
    r=ra.render(p.astype('f'),t.astype('i'),a,s0,726,620,ctr,'wire',aa=2)
    ra.save(r,n+'-l'+str(j),96)
  print(n,'still',flush=True)
def film():
 st=time.time()
 for f in range(1,171):
  a=48*ramp(f,131,149)*ramp(171-f,0,9)
  for n,p in [('S1',original(f)),('T1',w[f]),('X1',xpose(f))]:
   if n!='X1':
    rgba(n+'-m'+str(f),p,full[n],a,2010,(422,570),(0,-40,929),colors,2,88)
   rgba(n+'-a'+str(f),p,grey[n],a,2010,(422,570),(0,-40,929),None,2,88)
  if f%15==0:print(f,'frame',round(time.time()-st,1),flush=True)
if __name__=='__main__':
 if 'film' in sys.argv:film()
 else:still()
