"""Batch render V53.7 actual vertex arrays and world-space joint projections.
Run from V53.7:
 python -B Tools/vis537.py V0 D X
 python -B Tools/vis537.py V1 V2 V3 K1 K2 --workers 2
 python -B Tools/vis537.py K1 --passes gsx --frames 0 37 130 160
Stages: g,c eight directions; m,a film; r reference poses; s joints;
x PMX source joint comparison (K only). Whole-figure images are lossless in
geometry, simplified in shading. The fixed 23 points are semantic homologues,
not the full control hierarchy or actual length of every helper bone.
"""
from pathlib import Path
import os,sys,time,json,argparse,math,unicodedata
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1];W=R.parent;U=R/'Temp';O=R/'Review'
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMBA_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMBA_CACHE_DIR=str(U/'vis537cache'))
sys.path[:0]=[str(W/'V53.5/Tools'),str(W/'V53.3/Tools')]
import numpy as np,cv2
import kit535 as k
import poses533 as g
import raster533 as ra
ra.R=O
FRAMES=[0,1,13,25,37,85,120,130,140,150,160]
DX=('D','X')
VARS=['V0','V1','V2','V3','K1','K2','D','X']
PC=len(k.v);SC=PC+len(k.q)
SAMPLER={'g':(1810,780,1170,(0,-10,854)),'c':(1810,686,1152,(0,-10,854)),
 'motion':(2010,422,570,(0,-40,929)),'ref':(2050,536,720,(0,-30,925))}
def motion_angle(fr):
 # Includes all D/X key poses. Keep shoulder and hip marker projections in register.
 return float(35.*k.ramp(fr,130,140)*k.ramp(171-fr,0,10))
def sources():
 root=['上半身','上半身1','上半身2','首','頭']
 return root+[side+key for side in ('右','左')for key in ('肩','腕','ひじ','手首','中指１','足','ひざ','足首','つま先')]
def targets():
 main=['Spine','RibCage','Chest','Neck','Head']
 return ['DEF-'+e for e in main+[n+'.'+side for side in 'RL'for n in ['Shoulder','UpperArm_1','Forearm_1','Wrist','Finger_Middle1','Thigh_1','Knee_1','Foot','Toes']]]
def v0_legacy():
 # Optional internal cross-check, never a substitute for non-V0 data.
 z=np.load(W/'V53.5/Temp/bones.npz')
 names=z['names'].tolist();ix=[names.index(n)for n in targets()]
 m=z['M'][:,ix]
 points=z['heads'][0,ix]
 js=np.einsum('fnij,nj->fni',m[:,:,:3,:],np.c_[points,np.ones(len(points))])
 err=float(np.linalg.norm(js[k.s['frames']]-k.s['joints'],axis=2).max())
 assert err<.003,err
 return js
def readbones(n,source=False,allow_legacy=False):
 p=U/(n+'_bones.npz')
 if n=='V0' and not p.exists() and allow_legacy:
  return v0_legacy()
 with np.load(p)as z:
  pre='src_' if source else ''
  raw=z[pre+'names'].tolist()
  normalize=lambda y:unicodedata.normalize('NFKC',str(y))
  names=[normalize(y)for y in raw]
  wanted=sources() if source else targets()
  ix=[names.index(normalize(key)) for key in wanted]
  assert np.array_equal(z['frames'],np.arange(172)) if 'frames' in z else True
  js=z[pre+'heads'][:,ix].astype('d')
  assert js.shape==(172,23,3) and np.isfinite(js).all(),js.shape
  assert 1350<js[0,4,2]<1550,(n,pre,js[0,4])
  assert js[0,6,0]<0<js[0,15,0],(n,pre,js[0,6],js[0,15])
  return js
def mesh_arrays(recut=False):
 n=SC+len(np.load(k.U/'shorts.npz')['p'])
 short=np.load(k.U/'shorts.npz')['f']+SC
 tf=k.T+PC;tfw=tf[(k.body()[k.T,2]>105).all(1)]
 hd=k.F[np.isin(k.fl,k.head.split())]
 exclude=['0972','0973']+(['0940'] if recut else [])
 cloth=k.F[~np.isin(k.fl,exclude)]
 full=np.ascontiguousarray(np.vstack([cloth,tfw,short]),'i')
 grey=np.ascontiguousarray(np.vstack([hd,tf,short]),'i')
 colors=np.zeros((n,3),'f')
 for key in k.ids:colors[np.flatnonzero(k.lab==key)]=list(bytes.fromhex(g.style(key)[1]))
 groups={};g.head_groups(k.v,k.F[k.fl=='0010'],groups)
 for key,group in groups.items():
  ix=np.unique(np.vstack(group));colors[ix]=list(bytes.fromhex(key[1]))
  if key[0]=='Iris':colors[ix]=g.iris(k.v[ix])**(1/2.2)*255
 colors[PC:SC]=[244,210,206];colors[SC:]=[171,186,217]
 gray=np.tile(np.array([202,211,223],'f'),(n,1));gray[SC:]=[150,167,189]
 return full,grey,colors,gray
def read_coat(n):
 # Evaluated 0940 triangulation changes with pose. Keep all indices local
 # until the individual frame is requested, including the last natural pose.
 p=U/(n+'_coat.npz')
 if n in (*DX,'V0','V1') or not p.is_file():return None
 with np.load(p) as data:
  v=np.asarray(data['p'],'f')
  f=np.asarray(data['f'],'i')
 assert v.ndim==3 and v.shape[0]==172 and v.shape[-1]==3 and np.isfinite(v).all(),v.shape
 assert f.ndim==3 and f.shape[0]==172 and f.shape[-1]==3 and 0<=f.min()<=f.max()<v.shape[1],f.shape
 assert np.any(f,axis=(1,2)).all(),p
 print(n,'evaluated 0940:',v.shape[1],'vertices',flush=True)
 return v,f
def worn_frame(v,f,coat,i):
 if coat is None:return v,f
 verts,faces=coat
 fi=faces[i];fi=fi[np.any(fi,axis=1)]
 return np.vstack((v,verts[i])),np.vstack((f,fi+len(v)))
def load_subject(n,passes,legacy,coat=None):
 if n in DX:
  d=np.load(k.H/('Temp/refs'+n+'.npz'))
  assert np.array_equal(d['frames'],FRAMES)
  assert np.array_equal(d['names'],k.s['names'])
  return d['v'],np.asarray(d['f'],'i'),None,np.asarray(d['colors'],'f'),None,d['joints'],None
 full,grey,colors,gray=mesh_arrays(coat is not None)
 p=(W/'V53.6/Temp/film.npy') if n=='V0' else U/(n+'.npy')
 w=np.load(p,mmap_mode='r')
 assert w.shape==(172,len(colors),3),w.shape
 if coat is not None:
  tint=np.array(list(bytes.fromhex(g.style('0940')[1])),'f')
  colors=np.vstack((colors,np.broadcast_to(tint,(coat[0].shape[1],3))))
 j=readbones(n,False,legacy)if 's'in passes or ('x'in passes and n.startswith('K')) else None
 x=readbones(n,True,legacy)if 'x'in passes and n.startswith('K')else None
 return w,full,grey,colors,gray,j,x
# The projected chains connect matched anatomical pivots only.
# R/L are the subject's anatomical sides, not screen sides.
chains=[([0,1,2,3,4],(22,68,127)),([0,10,11,12,13],(184,67,38)),
        ([0,19,20,21,22],(0,116,105)),([3,5,6,7,8,9],(184,67,38)),
        ([3,14,15,16,17,18],(0,116,105))]
def overlay(canvas,joints,angle,cam,source=None):
 size,w,h,ctr=cam
 a=np.deg2rad(angle);co,si=math.cos(a),math.sin(a)
 # Orthographic homogeneous projection matches raster533; primitives drawn at 2x.
 def project(j):
  t=(j-np.asarray(ctr))@np.array([[co,si,0],[0,0,-1],[si,-co,0]]).T
  t[:,:2]=t[:,:2]*(2*h/size)+[w,h];return t
 base=project(joints)
 white=(249,252,255,255);ink=(26,48,75,255)
 def point(p):return tuple(np.round(p[:2]).astype(int))
 def line(a,b,col,z):cv2.line(canvas,point(a),point(b),col,z,cv2.LINE_AA)
 def dot(p,r,c):cv2.circle(canvas,point(p),r,c,-1,cv2.LINE_AA)
 if source is not None:
  for chain,_ in chains:
   for i,j in zip(chain,chain[1:]):line(base[i],base[j],(87,74,144,255),9)
  for j in base:dot(j,11,(87,74,144,255))
  base=project(source)
 segs=[]
 for chain,col in chains:
  for i,j in zip(chain,chain[1:]):
   segs.append((float(base[i,2]+base[j,2]),i,j,(*col,255)))
 for _,i,j,color in sorted(segs):
  a,b=base[i],base[j]
  line(a,b,white,9);line(a,b,color,5)
  d=b[:2]-a[:2];length=np.linalg.norm(d)
  if length>34:
   normal=np.array([-d[1],d[0]])/length
   middle=a[:2]+.28*d;hw=min(7.,.075*length)
   poly=np.round([a[:2]+.08*d,middle+hw*normal,a[:2]+.85*d,middle-hw*normal]).astype('i')
   cv2.fillConvexPoly(canvas,poly,color,cv2.LINE_AA)
 for idx in np.argsort(base[:,2]):
  r=8 if idx in (6,7,10,11,15,16,19,20) else 6
  color=next((*col,255)for ids,col in chains if idx in ids)
  dot(base[idx],r+2,white);dot(base[idx],r,color);dot(base[idx],max(2,r-4),white)
 return canvas
def draw(p,f,angle,cam,colors=None):
 size,w,h,ctr=cam
 return ra.render(np.asarray(p,'f'),f,angle,size,w,h,ctr,'clay'if colors is None else'wear',colors,aa=2)
def bones(p,f,angle,cam,js,x,dos,dox,tag,fr):
 size,w,h,ctr=cam
 # Thin clothing in bright neutral clay is the depth reference for the coloured rig.
 beauty=ra.render(np.asarray(p,'f'),f,angle,size,w*2,h*2,ctr,'clay',np.array([193,205,221],'f'),aa=1)
 for letter,flag in [('s',dos),('x',dox)]:
  if not flag:continue
  dim=overlay(beauty.copy()if dos and dox and letter=='s' else beauty,js,angle,cam,x if letter=='x'else None)
  im=cv2.resize(dim,(w,h),interpolation=cv2.INTER_AREA)
  mask=(im[:,:,3]!=255)&(im[:,:,3]>0)
  im[mask,:3]=np.minimum(255.,255.*im[mask,:3].astype(float)/im[mask,3:4])
  ra.save(im,tag+'-'+letter+str(fr),94)
def render(job):
 n,passes,frames,skip,allow_legacy=job
 t=time.perf_counter()
 coat=read_coat(n)
 w,full,grey,colors,gray,j,x=load_subject(n,passes,allow_legacy,coat)
 def need(letter,idx):
  return letter in passes and not(skip and (O/f'{n}-{letter}{idx}.webp').exists())
 count=0
 if n not in DX:
  cpos,cfaces=worn_frame(w[171],full,coat,171)
  for a in range(0,360,45):
   if need('g',a):
    ra.save(draw(w[0],grey,a,SAMPLER['g'],gray),f'{n}-g{a}',94);count+=1
   if need('c',a):
    ra.save(draw(cpos,cfaces,a,SAMPLER['c']),f'{n}-c{a}',94);count+=1
 for i,fr in enumerate(FRAMES if n in DX else range(172)):
  if frames and fr not in frames:continue
  a=motion_angle(fr)
  pos,faces=worn_frame(w[i],full,coat,i)
  if n not in DX and 1<=fr<=170:
   if need('m',fr):
    ra.save(draw(pos,faces,a,SAMPLER['motion'],colors),f'{n}-m{fr}',88);count+=1
   if need('a',fr):
    ra.save(draw(w[i],grey,a,SAMPLER['motion'],gray),f'{n}-a{fr}',88);count+=1
  if fr in FRAMES and need('r',fr):
   ra.save(draw(pos,faces,a,SAMPLER['ref'],colors),f'{n}-r{fr}',93);count+=1
  dos=need('s',fr);dox=x is not None and need('x',fr)
  if dos or dox:
   bones(pos,faces,a,SAMPLER['ref'],j[i],None if x is None else x[i],dos,dox,n,fr)
   count+=int(dos)+int(dox)
  if n not in DX and fr in (0,37,85,130,160):print(n,fr,count,round(time.perf_counter()-t,2),flush=True)
 print(n,'done',count,'views',round(time.perf_counter()-t,2),'s',flush=True)
 return count
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('models',nargs='+',choices=VARS)
 ap.add_argument('--frames',nargs='+',type=int,choices=range(172))
 ap.add_argument('--passes',default='gcmarsx')
 ap.add_argument('--workers',type=int,default=1)
 ap.add_argument('--skip',action='store_true')
 ap.add_argument('--legacy-v0',action='store_true')
 args=ap.parse_args()
 assert set(args.passes)<=set('gcmarsx') and len(args.models)==len(set(args.models))
 jobs=[(n,args.passes,args.frames,args.skip,args.legacy_v0)for n in args.models]
 if args.workers>1:
  import concurrent.futures as cf
  with cf.ProcessPoolExecutor(max_workers=min(args.workers,len(jobs)))as ex:print('total',sum(ex.map(render,jobs)))
 else:print('total',sum(map(render,jobs)))
if __name__=='__main__':main()
