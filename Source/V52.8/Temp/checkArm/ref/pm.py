from pathlib import Path
import io,numpy as np,struct,sys,zipfile,json
D=Path(__file__).resolve().parent;R=D.parents[3]
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'V51/Tools'))
import reference as ref
def pm(k):
 path=ref.zpaths[0 if k=='X' else 1]
 with zipfile.ZipFile(path) as z:
  b=z.read(next(m for m in z.infolist() if ref.zn(m).endswith('.pmx')))
 a=io.BytesIO(b)
 def r(t):return struct.unpack('<'+t,a.read(struct.calcsize('<'+t)))[0]
 def v():return list(struct.unpack('<3f',a.read(12)))
 assert a.read(4)==b'PMX '
 ver=r('f'); ng=r("B"); enc,ex,wv,t,m,bn,mm,rb=a.read(ng)
 def s():return a.read(r("i")).decode("utf-8" if enc else "utf-16le",errors="replace")
 def ib():return r({1:'b',2:'h',4:'i'}[bn])
 title=s(); en=s(); c=s(); ec=s()
 nv=r('i')
 pts=np.zeros((nv,8),np.float32)
 ws=np.zeros((nv,4),float);ids=np.zeros((nv,4),int)
 cnt=[0]*5
 for j in range(nv):
  pts[j]=struct.unpack('<8f',a.read(32));a.seek(ex*16,1)
  w=r('B');cnt[w]+=1
  for u in range((1,2,4,2,4)[w]):ids[j,u]=ib()
  if w==0:ws[j,0]=1
  elif w==1 or w==3:
   ws[j,0]=r('f');ws[j,1]=1-ws[j,0];a.seek(36*(w==3),1)
  elif w==2 or w==4:ws[j]=struct.unpack('<4f',a.read(16))
  a.seek(4,1)
 ni=r("i");F=np.frombuffer(a.read(ni*wv),dtype='<u'+str(wv)).reshape(-1,3)
 tex=[s() for i in range(r("i"))];mats=[];total=0
 for j in range(r("i")):
  name=s();ename=s(); diff=struct.unpack('<4f',a.read(16));a.seek(28,1);flag=r('B');a.seek(20,1)
  tid=r({1:'b',2:'h',4:'i'}[t]);a.seek(t+1,1);share=r('B');a.seek(1 if share else t,1);memo=s();nf=r("i")//3
  mats.append((name,tex[tid] if tid>=0 else '',total,total+nf,diff,flag))
  total+=nf
 assert total==len(F)
 nb=r('i');bones=[]
 for j in range(nb):
  name=s();e=s();loc=v();par=ib();level=r('i');fl=r('H')
  a.seek(bn if fl&1 else 12,1)
  inherit=(ib(),r('f')) if fl&0x300 else None
  if fl&0x400:a.seek(12,1)
  if fl&0x800:a.seek(24,1)
  if fl&0x2000:a.seek(4,1)
  if fl&0x20:
   a.seek(bn+8,1)
   for h in range(r('i')):
    a.seek(bn,1)
    if r('B'):a.seek(8*3,1)
  bones.append(dict(i=j,n=name,e=e,loc=loc,par=par,level=level,flag=fl,inherit=inherit))
 loc=np.array([b['loc']for b in bones])[:,[0,2,1]]
 n=[b['n'] for b in bones]
 scale=1386.6/loc[n.index('首'),2]
 p=pts[:,[0,2,1]].astype('d')*scale
 loc*=scale
  # placement coordinates X right, y back, z up
 return dict(k=k,title=title,bones=bones,loc=loc,p=p,f=F,ws=ws,ids=ids,mats=mats,scale=scale,cnt=cnt,n=n)
if __name__=='__main__':
 for k in 'DX':
  m=pm(k);b=m['bones'];n=m['n'];loc=m['loc']
  print(k,m['title'],m['cnt'],len(b),len(m['p']),m['scale'])
  with (D/f'{k}pm.txt').open('w',encoding='utf8')as f:
   for bm,q in zip(b,loc):
    i=bm['i'];v=np.sum(m['ws'][m['ids']==i]);g=bm['inherit']
    print(i,bm['n'],bm['e'],n[bm['par']]if bm['par']>=0 else '-',q.round(1),round(v,2),[n[g[0]],round(g[1],3)]if g else '-',file=f)
   for j,mat in enumerate(m['mats']):print('mat',j,mat[0],mat[2:4],mat[1],file=f)

