from pathlib import Path
import io,numpy as np,struct,sys,zipfile,json
T=Path(__file__).resolve().parent;D=T.parents[1]/'Temp/ref';R=T.parents[2];D.mkdir(exist_ok=True,parents=True)
sys.dont_write_bytecode=True
import os
def zn(m):
 if m.flag_bits&0x800:return m.filename
 try:return m.filename.encode('cp437').decode('gb18030')
 except UnicodeError:return m.filename
def pm(k):
 path=Path(os.environ['REF529_'+k]) if 'REF529_'+k in os.environ else next((Path.home()/'Downloads').glob('*终末地*'+('小刻' if k=='X' else '女管理员_无面具')+'*茶叶味香皂*.zip'))
 with zipfile.ZipFile(path) as z:
  b=z.read(next(m for m in z.infolist() if zn(m).endswith('.pmx')))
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
 return dict(k=k,sha=__import__('hashlib').sha256(b).hexdigest(),title=title,bones=bones,loc=loc,p=p,f=F,ws=ws,ids=ids,mats=mats,scale=scale,cnt=cnt,n=n)
