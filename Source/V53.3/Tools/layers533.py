"""Per-layer synchronized stress comparisons. Output images are projections from native mesh evaluations."""
import raster533 as r
import stretch533 as st
import numpy as np,json
cols=np.array([[64,125,152],[57,183,162],[251,214,117],[243,141,65],[223,57,61]],'f')
parts={'blue':['0940'],'white':['Dress'],'collar':['0937','0943','0974'],'arm':['0938','0939'],'skin':['0972']}
frames=[1,13,25,37,60,85,120,125,130,135,140,150,160]
res=dict(frames=frames,parts=parts,models={})
src=r.load('S0');ed=st.groups(src,True)[0]['skinShoulder']
def edgekey(e):return e.min(-1).astype('i8')*100000+e.max(-1)
for k in ['S0','S1']:
 d=r.load(k);p=np.load(r.U/('film'+k+'.npy'),mmap_mode='r');t=np.load(r.U/('tris'+k+'.npy'),mmap_mode='r')
 data=res['models'][k]={}
 for tag,ids in parts.items():
  stat=data[tag]={}
  for i in frames:
   f=t[i];ff=f[np.isin(d['labels'][f[:,0]],ids)]
   flat=p[1,ff];old=r.stress(p[1],ff);use=old>2
   skin=tag=='skin'
   if skin:
    use&=np.isin(edgekey(np.stack((ff,np.roll(ff,1,axis=1)),-1)),edgekey(ed),kind='sort')
   rat=np.where(use,r.stress(p[i],ff)/old,1).max(1)
   x,y,z=flat.mean(1).T;side= (abs(x)>=50)&(abs(x)<=150)&(z>=1110)&(z<=1340)&(y<0)
   ar=np.linalg.norm(np.cross(flat[:,1]-flat[:,0],flat[:,2]-flat[:,0]),axis=1)*.5
   if skin:stat[i]=round(float(max(rat)),5)
   else:stat[i]=dict(area=round(float(ar[side].sum()),3),pct=round(float(100*ar[side&(rat>=1.25)].sum()/ar[side].sum()),3) if side.any() else None)
   col=cols[np.searchsorted(np.array([1.12,1.25,1.5,2.],'f'),rat,side='right')]
   if skin:col[~use.any(1)]=[174,194,209]
   if skin:
    ctr=p[i,61323+9710];angle=78;size=315
   else:ctr=(0,0,1260 if tag!='collar' else 1320);angle=0;size={'blue':416,'white':416,'arm':615,'collar':320}[tag]
   r.save(r.render(p[i],ff,angle,size,800,580,ctr,'heat',facecolors=col),f'{k}-iso{tag}_{i}',96)
  print(k,tag,stat[37],stat[130],flush=True)
(r.D/'Audit/layers533.json').write_text(json.dumps(res,allow_nan=False),encoding='utf8')
