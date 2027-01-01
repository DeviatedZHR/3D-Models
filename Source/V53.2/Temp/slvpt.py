import sys,pathlib
sys.dont_write_bytecode=True
root=pathlib.Path('D:/model/V53.2')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53.1/Tools')]
from core531 import *
from sleeve12 import mesh,points,spin
from sleeve13 import coords
rr.load(root/"Temp/mix2.blend");sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0);ob=ids(sc)
import polish532 as sleeve532,hits532 as h
from slvreport import outline
print(sleeve532.apply(sc,ob),flush=True)
names=('0938','0939')
h.parts={k:v for k,v in h.parts.items()if set(names)&set(v.split('/'))}
need=set('/'.join(h.parts.values()).split('/'))
geo={};peaks={};hits={};edges={n:sleeve532.edge(ob[n])for n in names}
for frame in (list(range(172)) if 'all'in args else [0,1,5,13,37,61,84,105,119,120,121,130,137,140,150,160,171]):
 activate(sc,frame);v=[];g={};ix=0
 for n in need:
  m=mesh(ob[n]);p=points(m);m.calc_loop_triangles()
  f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  g[n]=(slice(ix,ix+len(p)),f,f.tolist())
  ix+=len(p);v.append(p)
  if n in names:
   geo.setdefault(n,{})[frame]=p
   if frame==171:print(n,outline(p[f],("L" if n=="0938" else "R")),flush=True);np.savez(root/'Temp'/('slv'+n+'.npz'),p=p,f=f)
 vw=np.concatenate(v)
 for k,b in h.sample(vw,g).items():
  if b:hits.setdefault(k,[]).append([frame,b])
print('hits',[(k,len(l),l[:6])for k,l in hits.items()],flush=True)
d=np.load(U/'Q1.npz');tag=d['ids'][d['part']]
prev=np.load(U/'filmQ1.npy',mmap_mode='r')
results={}
for n in names:
 a,b=edges[n].T;records={}
 fs=[i for i in geo[n] if i<171 and i>0]
 for lab,v in [('old',prev[:,tag==n][fs]),('new',np.stack([geo[n][i]for i in fs]))]:
  z=v[0,edges[n]].mean(1)
  l=np.linalg.norm(v[:,a]-v[:,b],axis=2);rat=l/np.maximum(l[0],.001);records[lab]={}
  if n=='0938':
   j=np.flatnonzero((a==945)&(b==1147))[0]
   print(lab,'target',l[0,j],l[fs.index(137),j],rat[:,j].max())
  for area,mask in [('all',z[:,0]!=0),('upper',(abs(z[:,0])>=70)&(abs(z[:,0])<=200)&(z[:,2]>1150)&(z[:,2]<1390)),('ax',(abs(z[:,0])<=160)&(z[:,2]>1180)&(z[:,2]<1280)&(abs(z[:,1])<55))]:
   ix=np.flatnonzero((l[0]>2)&mask);r=rat[:,ix]
   j,i=np.unravel_index(r.argmax(),r.shape)
   row=[round(float(r.max()),4),fs[j],edges[n][ix[i]].tolist(),int((r>2).sum()),int((r>2).any(1).sum()),round(float(np.percentile(r,95,axis=1).max()),4)]
   records[lab][area]=row
   print(n,lab,area,row,flush=True)
 results[n]=records
(root/'Temp'/'slvtrial.json').write_text(json.dumps(dict(hits=hits,metrics=results)),'utf8')


