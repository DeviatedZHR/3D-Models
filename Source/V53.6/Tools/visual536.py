from ctx536 import *
from kit535 import *
sys.path.insert(0,str(H/'Tools'))
import poses533 as g
import raster533 as ra
ra.R=R6/'Review'
w=np.load(U6/'film.npy',mmap_mode='r')
sc=scut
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
for d in [full,grey,anatomy]:d['U1']=d['T1']
def still():
 for a in range(0,360,45):
  rgba('U1-g'+str(a),w[0],grey['T1'],a,1810,(780,1170),(0,-10,854),grayC)
  rgba('U1-c'+str(a),w[171],full['T1'],a,1810,(686,1152),(0,-10,854))
 for n,p in [('S1',original(0)),('T1',old[0]),('U1',w[0])]:
  for j,(a,s0,ctr)in enumerate([(90,468,(0,-28,1236)),(0,439,(0,-4,1268)),(0,590,(0,-6,879)),(0,460,(0,-8,687)),(0,540,(0,-7,352)),(90,540,(0,-6,353)),(19,997,(0,-3,592)),(135,486,(0,5,889))]):
   rgba(n+'-b'+str(j),p,grey[n],a,s0,(738,730) if j!=6 else (620,954),ctr,grayC,2,96)
   if j in (0,2,3,4):
    r=ra.render(p.astype('f'),grey[n].astype('i'),a,s0,738,730,ctr,'wire',aa=2)
    ra.save(r,n+'-lq'+str(j),96)
  print(n,'detail',flush=True)
 for i in 'DX':
  d=np.load(H/('Temp/refs'+i+'.npz'));pt=d['v']
  for j,f in enumerate(d['frames']):
   a=35 if f>=140 else 0
   rgba(i+'-r'+str(f),pt[j],d['f'],a,2050,(495,720),(0,-30,925),d['colors'].astype('f'),2,92)
   if i=='X':
    for lab2,p in [('T1',old[f]),('U1',w[f])]:
     rgba(lab2+'-r'+str(f),p,full[lab2],a,2050,(495,720),(0,-30,925),colors,2,92)
 print('done',flush=True)
def film():
 st=time.time()
 for f in range(1,171):
  a=48*ramp(f,131,149)*ramp(171-f,0,9)
  rgba('U1-m'+str(f),w[f],full['T1'],a,2010,(422,570),(0,-40,929),colors,2,88)
  rgba('U1-a'+str(f),w[f],grey['T1'],a,2010,(422,570),(0,-40,929),None,2,88)
  if f%15==0:print(f,'frame',round(time.time()-st,1),flush=True)
if __name__=='__main__':
 if 'film' in sys.argv:film()
 else:still()
