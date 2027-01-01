from shell import *
def check(p,T):
 ff,idx,mp=weld(p,T,9)
 a,b,c=p[ff].transpose(1,0,2)
 n=np.cross(b-a,c-a);A=lens(n)/2
 E=np.stack([np.sort(ff[:,[i,(i+1)%3]],axis=1)for i in range(3)],axis=1)
 L=lens(p[E[:,:,0]]-p[E[:,:,1]])
 quality=4*np.sqrt(3)*A/(L**2).sum(1)
 E=E.reshape(-1,2)
 _,iv,occ=np.unique(E,axis=0,return_inverse=True,return_counts=True)
 r=iv.ravel().argsort()
 h=(r[occ[iv.ravel()[r]]==2]//3).reshape(-1,2)
 cos=(unit(n[h[:,0]])*unit(n[h[:,1]])).sum(1)
 angle=np.rad2deg(np.arccos(np.clip(cos,-1,1)))
 sub=ff[h[:,0]]
 z=a[h[:,0],2]
 for name,s in [('main',(h>=len(G)).any(1)),('join',(h>=len(G)).sum(1)==1),('old',(h<len(G)).all(1))]:
  i=angle[s]
  print(name, 'normal angle',np.percentile(i,[50,90,95,99,100]).round(2))
 print('quality', np.percentile(quality[len(G):],[0,1,5,50]))
 mask=(h>=len(G)).any(1)
 for i in np.argsort(angle*mask)[-12:]:
  print(angle[i].round(1),ff[h[i]].tolist(),a[h[i,0]].round().astype(int).tolist())
if __name__=='__main__':
 d=np.load(ROOT/'Temp/chest.npz');check(np.vstack([q,d['v']]),np.vstack([G,d['t']]))
