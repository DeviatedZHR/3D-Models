"""Direct orthographic mesh rasterizer. Depth, shading, per-triangle edge ratios and barycentric edges."""
from pathlib import Path
import os,sys,json,math,time
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,cv2
from numba import njit
cv2.setNumThreads(2)
D=Path(__file__).resolve().parents[1];U=D/'Temp';R=D/'Review/Study';R.mkdir(exist_ok=True)
norm=lambda x:np.linalg.norm(x,axis=-1)
def unit(v):return v/np.maximum(1.e-9,norm(v)[:,None])
@njit(cache=True)
def raster(p,f,v,fc,tint,wire,w,h,edges):
 zt=np.full((h,w),-1e5,np.float32);pix=np.empty((h,w,3),np.uint8)
 for n in range(f.shape[0]):
  i,j,k=f[n,0],f[n,1],f[n,2]
  x,y,z=p[i,0],p[i,1],p[i,2];x1,y1,z1=p[j,0],p[j,1],p[j,2];x2,y2,z2=p[k,0],p[k,1],p[k,2]
  l=max(0,math.ceil(min(x,x1,x2)));r=min(w-1,math.floor(max(x,x1,x2)))
  if r<l:continue
  u=max(0,math.ceil(min(y,y1,y2)));b=min(h-1,math.floor(max(y,y1,y2)))
  if u>b:continue
  e=x1-x;d=y1-y;g=x2-x;h2=y2-y;de=e*h2-d*g
  if abs(de)<1.e-7:continue
  a1=h2/de;a2=-g/de;b1=-d/de;b2=e/de
  if wire:
   c1=abs(de)/max(1.e-6,math.hypot(g,h2));c2=abs(de)/max(1.e-6,math.hypot(e,d));c3=abs(de)/max(1.e-6,math.hypot(g-e,d-h2))
  for yy in range(u,b+1):
   for xx in range(l,r+1):
    a=a1*(xx-x)+a2*(yy-y);c=b1*(xx-x)+b2*(yy-y);o=1-a-c
    if min(a,c,o)<-1e-6:continue
    zz=z*o+z1*a+z2*c
    if zz<=zt[yy,xx]:continue
    zt[yy,xx]=zz
    t=1.
    if wire:t=max(0.,min(1.,(min(a*c1 if edges[n,0] else 100.,c*c2 if edges[n,1] else 100.,o*c3 if edges[n,2] else 100.)-.12)*.83))
    for ch in range(3):
     value=v[i,ch]*o+v[j,ch]*a+v[k,ch]*c
     if tint:value=value*fc[n,ch]/195.
     pix[yy,xx,ch]=min(255.,max(0.,value*t+(1-t)*(21+ch*15)))
 return pix,zt
@njit(cache=True)
def shade(pix,z,scale,soft):
 h,w=z.shape;bg=np.array([240,244,247]);im=np.empty((h,w,4),np.uint8)
 for y in range(h):
  for x in range(w):
   a=z[y,x]
   if a<-99000:
    for c in range(3):im[y,x,c]=0
    im[y,x,3]=0;continue
   occ=0.;edge=0.
   for i in range(16):
    ang=(i%8)*.78539816+(i//8)*.393
    dist=2 if i<8 else 8
    xx=min(w-1,max(0,x+int(round(dist*math.cos(ang)))))
    yy=min(h-1,max(0,y+int(round(dist*math.sin(ang)))))
    v=(z[yy,xx]-a)*scale
    if v>dist*.76 and v<130:occ+=min(1.,(v/dist-.76)*.68)
    if v< -10 and dist==2:edge+=1.
   q=1-soft*min(.42,.026*occ+.036*edge)
   for c in range(3):im[y,x,c]=int(pix[y,x,c]*q)
   im[y,x,3]=255
 return im
def save(image,name,quality=91):
 assert cv2.imwrite(str(R/(name+'.webp')),cv2.cvtColor(image,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,quality])
def render(p,f,angle,size,w,h,ctr,mode,cols=None,facecolors=None,aa=2,topo=None):
 a=math.radians(angle);c,s=math.cos(a),math.sin(a)
 rot=np.array([[c,s,0],[0,0,-1],[s,-c,0]],'f')
 pts=np.ascontiguousarray((p-np.array(ctr,'f'))@rot.T,dtype='f')
 A=pts[f[:,1]]-pts[f[:,0]];B=pts[f[:,2]]-pts[f[:,0]]
 n=np.cross(A,B);n*=np.where(n[:,2:3]>0,1.,-1.)
 # Area weighted shading in view space with two-sided normals.
 vn=np.zeros_like(pts)
 for j in range(3):
  for ch in range(3):vn[:,ch]+=np.bincount(f[:,j],weights=n[:,ch],minlength=len(pts))
 m=unit(vn)
 lum=.50+.48*np.maximum(0,m@np.array([-.52,-.63,.58],'f'))+.13*np.maximum(0,m@np.array([.58,-.39,.66],'f'))+.08*(1.-abs(m[:,2]))
 if cols is None:cols=np.array([202,211,223] if mode!='wire'else [147,198,209],'f')
 if mode=='heat':lum=.81+.19*lum
 vc=np.ascontiguousarray(lum[:,None]*cols,dtype='f')
 w2,h2=w*aa,h*aa;scale=h2/size
 pts[:,:2]*=scale;pts[:,0]+=w2*.5;pts[:,1]+=h2*.5
 fx=facecolors is not None;fc=np.ascontiguousarray(facecolors,dtype='f') if fx else np.zeros((1,3),'f')
 edges=np.ones((len(f) if mode=='wire' else 1,3),np.bool_)
 if topo is not None:
  def u(a):return a.min(1).astype('i8')*len(p)+a.max(1)
  src=u(topo)
  for j,mask in enumerate([(0,2),(0,1),(1,2)]):edges[:,j]=np.isin(u(f[:,mask]),src,kind='sort')
 rgb,depth=raster(pts,f,vc,fc,fx,mode=='wire',w2,h2,edges)
 im=shade(rgb,depth,scale,.4 if fx else .96)
 if aa!=1:
  # Resolve alpha coverage of samples with a transparent background.
  im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
  mask=(im[:,:,3]!=255)&(im[:,:,3]>0)
  im[mask,:3]=np.minimum(255.,255.*im[mask,:3].astype(float)/im[mask,3:4])
 return im
def load(k):
 d=dict(np.load(U/(('refs'if k in 'DX'else '')+k+'.npz')))
 if k in 'DX':
  d['labels']=np.array(['skin'if i==9 else 'cloth'if 10<=i<=13 else 'other'for i in d['part']])
 else:d['labels']=d['ids'][d['part']]
 d['f']=np.ascontiguousarray(d['f'],dtype='i')
 d['v']=d['v'].astype('f')
 return d
def filt(d,parts):return d['f'][np.isin(d['labels'],parts)[d['f']].all(1)]
def clothlist(k):return ['cloth']if k in 'DX' else ['0937','0938','0939','0940','0943','0974','Dress','0935','0936','0941','0942','Cascade','Middle','Turn']
def lines(f):return np.unique(np.sort(np.concatenate([f[:,(0,1)],f[:,(0,2)],f[:,(1,2)]]),axis=1),axis=0)
def stress(p,f):
 a=p[f];return np.maximum(.001,norm(a-np.roll(a,1,axis=1)))
def edge_ratio(p,ix):return norm(p[ix[:,0]]-p[ix[:,1]])
def statistics(d,k):
 v=d['v'];base=v[1];out={}
 for label,parts in [('torso',['cloth'] if k in 'DX' else ['0937','0938','0939','0940','0943','0974','Dress']),('lower',clothlist(k)),('skin',['skin']if k in 'DX'else['0972']),('blue',['0940'])]:
  if k in 'DX' and label=='blue':continue
  f=filt(d,parts);e=lines(f);x,y,z=base[e].mean(1).T
  mask=edge_ratio(base,e)>2.
  if label=='torso':mask&=(abs(x)>=70)&(abs(x)<=200)&(z>=1150)&(z<1390)
  if label=='lower':mask&=(z>=680)&(z<1070)&(abs(x)<=240)
  e=e[mask];l0=edge_ratio(base,e)
  info=out[label]={'n':int(len(e)),'frames':{}}
  for m,p in zip(d['frames'],v):
   ratios=edge_ratio(p,e)/l0
   info['frames'][int(m)]=[int((ratios>2).sum()),round(float((ratios>2).mean()*100),3),round(float(np.percentile(ratios,95)),4),round(float(ratios.max()),4)]if len(ratios)else [None]*4
 return out
def main(k):
 t=time.time();d=load(k);p0=d['v'][1];ff=d['f'];f0=d['v'][0];ref=k in 'DX';samples=d['frames'].tolist()
 if 'study'in sys.argv:
  stat=statistics(d,k);(D/f'Audit/strain{k}.json').write_text(json.dumps(stat,indent=1),'utf8')
  if not ref:ff=ff[d['labels'][ff[:,0]]!='0012']
  body=filt(d,['0972','0973','0010','0538','0539','0422','0423']) if not ref else None
  for a in [0] if 'quick'in sys.argv else range(0,360,45):
   for kind in (['clay','wear']if ref else['clay','body']):
    p=render(p0,body if kind=='body'else ff,a,1870,650,1120,(0,0,880),kind,d['colors'] if kind=='wear'else None)
    save(p,f'{k}-{kind}{a}')
  print('rotations',k,time.time()-t,flush=True)
  if k.startswith('S'):
   relaxed=np.load(U/('natural'+k+'.npz'))['v'][0]
   for a in range(0,360,45):
    for kind in ('body','clay'):
     save(render(relaxed,body if kind=='body'else ff,a,1870,650,1120,(0,0,880),kind),f'{k}-relax{kind}{a}')
 if 'layers'in sys.argv and not ref:
  relaxed=np.load(U/('natural'+k+'.npz'))['v'][0];lab=d['labels']
  human=['0972','0973','0010','0538','0539','0422','0423'];dress=['Dress']
  coat=['0937','0938','0939','0940','0943','0974','0935','0936','0941','0942','Cascade','Middle','Turn']
  colors=np.tile(np.array([184,181,195],'f'),(len(lab),1))
  for names,rgb in [(human,[215,196,201]),(dress,[233,234,240]),(coat,[75,96,148]),(['0538','0539'],[196,203,216])]:
   colors[np.isin(lab,names)]=rgb
  for j,subset in enumerate([human,human+dress,human+dress+coat,None]):
   for a in (0,45,90,180):
    save(render(relaxed,filt(d,subset) if subset else ff,a,1870,650,1120,(0,0,880),'wear',colors),f'{k}-layer{j}_{a}')
 if k in ('S0','S1') and 'sewn'in sys.argv:
  sew=np.load(U/('sewn'+k+'.npz'))
  relaxed=np.load(U/('natural'+k+'.npz'))['v'][0]
  worn=np.vstack([relaxed,sew['v'][171]])
  tri=sew['f']+len(relaxed)
  for a in range(0,360,45):
   save(render(worn,np.vstack([ff,tri]),a,1870,650,1120,(0,0,880),'clay'),f'{k}-relaxclay{a}')
  for j,subset in enumerate([human,human+dress,human+dress+coat,None]):
   if j:
    for a in (0,45,90,180):
     save(render(worn,np.vstack([filt(d,subset) if subset else ff,tri]),a,1870,650,1120,(0,0,880),'wear',np.vstack([colors,np.tile(np.array([232,230,241],'f'),(len(worn)-len(colors),1))])),f'{k}-layer{j}_{a}')
 if 'test'in sys.argv:
  cloth=filt(d,clothlist(k))
  tri=stress(p0,ff);msk=np.isin(d['labels'],clothlist(k))[ff].all(1)
  for m,v in zip(samples,d['v']):
   if 'quick'in sys.argv and m not in (37,160):continue
   rat=np.where(tri>2.,stress(v,ff)/tri,1.).max(1)
   col=np.zeros((len(ff),3),'f')+[126,142,160]
   for threshold,rgb in [(0,[64,125,152]),(1.12,[57,183,162]),(1.25,[251,214,117]),(1.5,[243,141,65]),(2.,[223,57,61])]:col[(rat>=threshold)&msk]=rgb
   for a in [0,78]:
    save(render(v,ff,a,2070,790,940,(0,0,945),'heat',facecolors=col),f'{k}-stress{m}_{a}',93)
   if ref:
    a={120:35,130:-30,140:63,150:65,160:70}.get(m,0)
    save(render(v,ff,a,2070,790,940,(0,0,945),'wear',d['colors']),f'{k}-pose{m}')
  print('actions',k,time.time()-t,flush=True)
 if 'wire'in sys.argv:
  for key,m,a,ctr,size,bodyonly in [('sh',0,-26,(-124,0,1312),340,0),('ax',37,-30,(-142,0,1310),395,0),('arm',120,34,(185,-34,1070),520,0),('waist',1,-39,(0,0,970),570,0),('leg',150,74,(0,-12,505),885,0),('neck',0,-29,(-53,0,1308),345,1),('knee',150,57,(0,-165,445),570,1),('pelvis',0,35,(0,0,911),535,1),('hand',0,14,(422,0,940),238,1),('boot',1,51,(74,-49,100),346,0),('hem',160,158,(0,-76,635),619,0),('pin',1,0,(0,-135,1318),195,0)]:
   if ref and (bodyonly or key=='pin'):continue
   idx=samples.index(m);v=d['v'][idx]
   if key=='hand':ctr=d['joints'][idx,d['names'].tolist().index('wristL')]+[27,0,-39]
   if key=='arm':ctr=d['joints'][idx,d['names'].tolist().index('elbowL')]
   if key in ('leg','knee'):ctr=d['joints'][idx,d['names'].tolist().index('kneeL')]
   if key in ('sh','ax'):ctr=d['joints'][idx,d['names'].tolist().index('shoulderR')]+[0,0,-42]
   f=filt(d,['0972','0973']) if bodyonly else ff
   save(render(v,f,a,size,760,660,ctr,'wire',topo=d.get('edge')),f'{k}-wire{key}',95)
  print('wire',k,time.time()-t,flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k in ['S0','S1','D','X']:main(k)
