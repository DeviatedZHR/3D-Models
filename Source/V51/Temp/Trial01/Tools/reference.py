from pathlib import Path
import zipfile,io,hashlib,struct,collections

zpaths=[Path(r"C:\Users\asus\Downloads")/x for x in ["【明日方舟：终末地】小刻_by_茶叶味香皂_7830062dd07c0f8e098b45c73d130c13.zip","【明日方舟：终末地】女管理员_无面具_by_茶叶味香皂_0d417310ca56b031ff43648c04ab4db3.zip"]]
def zn(m):
    if m.flag_bits&0x800: return m.filename
    try:return m.filename.encode('cp437').decode('gb18030')
    except:return m.filename

import numpy as np
def parse(b):
 a=io.BytesIO(b)
 def r(t):return struct.unpack("<"+t,a.read(struct.calcsize("<"+t)))[0]
 assert a.read(4)==b'PMX '
 ver=r('f'); ng=r("B"); enc,ex,v,t,m,bn,mm,rb=a.read(ng)
 def s():return a.read(r("i")).decode("utf-8" if enc else "utf-16le",errors="replace")
 title=s(); en=s(); c=s(); ec=s()
 nv=r('i')
 pts=np.zeros((nv,8),np.float32)
 for j in range(nv):
  pts[j]=struct.unpack('<8f',a.read(32));a.seek(ex*16,1)
  w=r('B');a.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[w]+4,1)
 ni=r("i");F=np.frombuffer(a.read(ni*v),dtype='<u'+str(v)).reshape(-1,3)
 tex=[s() for i in range(r("i"))];mats=[];total=0
 for j in range(r("i")):
  name=s();ename=s(); diff=struct.unpack('<4f',a.read(16));a.seek(28,1);flag=r('B');a.seek(20,1)
  tid=r({1:'b',2:'h',4:'i'}[t]);a.seek(t+1,1);share=r('B');a.seek(1 if share else t,1);memo=s();nf=r("i")//3
  mats.append((name,tex[tid] if tid>=0 else '',total,total+nf,diff,flag))
  total+=nf
 assert total==len(F)
 nb=r('i');bones=[]
 for j in range(nb):
  name=s();e=s();loc=struct.unpack('<3f',a.read(12));a.seek(bn+4,1);fl=r('H')
  a.seek(bn if fl&1 else 12,1)
  if fl&0x300:a.seek(bn+4,1)
  if fl&0x400:a.seek(12,1)
  if fl&0x800:a.seek(24,1)
  if fl&0x2000:a.seek(4,1)
  if fl&0x20:
   a.seek(bn+8,1)
   for k in range(r('i')):
    a.seek(bn,1)
    if r('B'):a.seek(24,1)
  bones.append((name,loc))
 return title,pts,F,tex,mats,bones,ex
def pm(p):
 with zipfile.ZipFile(p) as z:
  b=z.read(next(m for m in z.infolist() if zn(m).endswith('.pmx')))
 return parse(b)


def read_refs():
 for ix,path in enumerate(zpaths):
  name,pts,F,tex,mats,bones,ex=pm(path)
  p=dict(bones)
  s=1386.6/p['首'][1]
  yield ('X' if ix==0 else 'D'),pts,F,mats,p,s
if __name__=='__main__':
 import json
 out={}
 for key,pts,F,mats,p,s in read_refs():
  out[key]=dict(scale_mm=s,triangles=len(F),v=len(pts),anchors_mm={n:(np.array(p[n])[[0,2,1]]*s).tolist() for n in ('首','左足','左ひざ','左足首','左腕','左ひじ','左手首','右腕','右足')})
 (Path(__file__).resolve().parents[1]/'Audit'/'refs.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),encoding='utf8')
