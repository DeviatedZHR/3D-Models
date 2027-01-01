"""Reference motion for V52.10. Read-only source assets. Private intermediates only."""
from pathlib import Path
import numpy as np, os,sys,zipfile,struct,io,json,hashlib
from scipy.spatial.transform import Rotation
from PIL import Image
sys.dont_write_bytecode=True
V=Path(__file__).resolve().parents[1];D=V/'Temp';P=V.parent/'V52.9';F=P/'Temp/ref'
sys.path.insert(0,str(P/'Tools/ref529'))
from pm import pm,zn
from retarget import swing
frames=[0,1,13,25,37,85,120,130,140,150,160]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mesh(k):
 path=Path(os.environ['REF529_'+k])if 'REF529_'+k in os.environ else next((Path.home()/'Downloads').glob('*终末地*'+('小刻'if k=='X'else'女管理员_无面具')+'*茶叶味香皂*.zip'))
 m=pm(k)
 mm=dict(np.load(F/(k+'.npz')))
 assert str(mm['sha'])==m['sha'] and np.array_equal(mm['p'],m['p']) and np.array_equal(mm['f'],m['f'])
 m['part']=mm['part'];m['parents']=mm['parents'];f=m['f'].astype('i')
 assert np.max(abs(m['ws'].sum(1)-1))<1e-5 and sum(m['cnt'][3:])==0
 with zipfile.ZipFile(path)as z:
  a=io.BytesIO(z.read(next(it for it in z.infolist() if zn(it).endswith('.pmx'))))
  a.seek(8);enc,ex,wv,t,mt,bn,mmid,rb=a.read(a.read(1)[0])
  def i():return struct.unpack('<i',a.read(4))[0]
  for t in range(4):a.seek(i(),1)
  nv=i(); assert nv==len(m['p']);u=np.empty((nv,2));n=np.empty((nv,3))
  for j in range(nv):
   a.seek(12,1);x,y,z1,s,t=struct.unpack('<5f',a.read(20));u[j]=[s,t];n[j]=[x,z1,y];a.seek(16*ex,1)
   b=a.read(1)[0];a.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[b]+4,1)
  assert i()==3*len(f)
  p=m['p'][f]
  dot=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),n[f].mean(1))
  flip=np.sum(dot<0)>len(dot)*.5
  if flip:f=f[:,[0,2,1]]
  colors=np.zeros((nv,3),dtype='u1')
  keep=np.ones(len(f),bool);renderStats=[]
  for l,(name,tex,b,e,diff,flag)in enumerate(m['mats']):
   ix=np.where(m['part']==l)[0]
   if not tex or l in (4,8):keep[b:e]=False;continue
   with Image.open(io.BytesIO(z.read(tex.replace(chr(92),'/'))))as im:
    im=im.convert('RGBA');w,h=im.size;px=np.asarray(im)
    def get(uv):
     x,y=(uv*[w,h]-.5).T;x0=np.floor(x).astype('i');y0=np.floor(y).astype('i')
     fy=(y-y0)[:,None];fx=(x-x0)[:,None]
     a=px[y0%h,x0%w]*(1-fx)+px[y0%h,(x0+1)%w]*fx
     b=px[(y0+1)%h,x0%w]*(1-fx)+px[(y0+1)%h,(x0+1)%w]*fx
     return a*(1-fy)+b*fy
    c=get(u[ix]);colors[ix]=np.clip(np.rint(c[:,:3]*diff[:3]),0,255).astype('u1')
    if 'Alpha' in name:
     alpha=get(u[f[b:e]].mean(1))[:,3]
     keep[b:e]=alpha>42.
    renderStats.append([name,l,len(ix),tex,list(np.median(colors[ix],axis=0).astype(float)),int((~keep[b:e]).sum())])
    del px
 print(k,renderStats,flip,flush=True)
 return m,colors,f[keep],renderStats

def sequence():
 file=D/'seqA0.npz'
 if file.exists():
  s=dict(np.load(file)); s['f']=s['f']if 'f'in s else s['frames']
  order=[list(s['f']).index(f) for f in frames]
  for a in 'fhrt':s[a]=s[a][order]
 else:
  file=F/'sequence.npz';s=dict(np.load(file));src=np.load(F/'AR2.npz')
  assert np.array_equal(src['n'],s['bn'])
  h=src['loc'].astype(float)
  t=h+np.einsum('nji,nj->ni',s['r'][0],s['t'][0]-s['h'][0])
  r=np.repeat(np.eye(3)[None],len(h),axis=0)
  order=[list(s['f']).index(f) for f in frames[1:6]]
  for a,v in zip('htr',[h,t,r]):s[a]=np.concatenate([v[None],s[a][order]],0)
  s['f']=np.array(frames[:6])
 assert max(s['h'][0,:,2])>1000 and s['f'][0]==0
 s['file']=file
 return s

def leg(hip,knee,ankle,ground_offset,hip_offset):
 # Match foot target relative to the reference ankle while keeping its own femur/tibia.
 a=knee-hip;b=ankle-knee
 goal=ankle-hip+ground_offset-hip_offset
 length=np.linalg.norm(goal)
 e=goal/length
 L=np.linalg.norm(a);M=np.linalg.norm(b)
 assert abs(L-M)<length<L+M+.002,(length,L,M)
 t=(L*L-M*M+length**2)/(2*length)
 pole=np.array([0.,-1.,0.]);pole-=e*(pole@e)
 knee_to=e*t+pole*(max(0.,L*L-t*t)**.5/np.linalg.norm(pole))
 return swing(a,knee_to),swing(b,goal-knee_to)
def retarget(m,s,j):
 h,t,r=[dict(zip(s['bn'],s[k][j]))for k in ['h','t','r']]
 rest=dict(zip(s['bn'],s['h'][0]))
 loc,par,n,p,ids,w=[m[k]for k in ['loc','parents','n','p','ids','ws']]
 R=np.zeros((len(n),3,3));q=np.zeros_like(loc);absr={};childr={};shift={}
 for i,name in [(13,'Spine'),(14,'Spine'),(15,'RibCage'),(16,'Chest'),(17,'Neck'),(18,'Head')]:
  absr[i]=r['DEF-'+name]
 hip=lambda heads: np.mean([heads['DEF-Thigh_1.'+z]for z in 'LR'],axis=0)
 root=hip(h)-hip(rest);hip0=np.mean([loc[n.index(z+'足')] for z in '左右'],axis=0)
 leg_ex={}
 for label,side in [('左','.L'),('右','.R')]:
  b=n.index(label+'肩');absr[b]=r['DEF-Shoulder'+side]
  arm='DEF-Shoulder'+side;ch='DEF-Chest'
  shift[b]=h[arm]-h[ch]-r[ch]@(rest[arm]-rest[ch])
  for a,c,u in [('腕','ひじ','UpperArm_1'),('ひじ','手首','Forearm_1'),('手首','中指１','Wrist')]:
   i=n.index(label+a);k=n.index(label+c);u='DEF-'+u+side
   R0=r[u];absr[i]=swing(R0@(loc[k]-loc[i]),t[u]-h[u])@R0
  i=n.index(label+'ダミー')+1
  for finger in ['Thumb','Index','Middle','Ring','Pinky']:
   parent='DEF-Wrist'+side
   for l in range(1,4):
    u=f'DEF-Finger_{finger}{l}'+side;childr[i]=r[parent].T@r[u];parent=u;i+=1
  for a,u in [('足','Thigh_1'),('ひざ','Knee_1'),('足首','Foot'),('つま先','Toes')]:
   absr[n.index(label+a)]=r['DEF-'+u+side]
   absr[n.index(label+(a+'D' if a!='つま先'else'足先EX'))]=r['DEF-'+u+side]
  foot='DEF-Foot'+side
  if int(s['f'][j]) in (140,150,160):
   i,b,c=[n.index(label+z)for z in ('足','ひざ','足首')]
   hipmove=root+(absr[13]-np.eye(3))@(loc[i]-hip0)
   ah,ak=leg(loc[i],loc[b],loc[c],h[foot]-rest[foot],hipmove)
   for a,rr in [('足',ah),('ひざ',ak)]:
    absr[n.index(label+a)]=rr
    absr[n.index(label+a+'D')]=rr
   leg_ex[c]=loc[c]+h[foot]-rest[foot]
 done=set()
 def fk(i):
  if i in done:return
  pr=par[i]
  if pr>=0:fk(pr)
  R[i]=absr[i] if i in absr else (R[pr]@childr[i] if i in childr else R[pr] if pr>=0 else np.eye(3))
  q[i]=loc[i] if pr<0 else q[pr]+R[pr]@(loc[i]-loc[pr])
  if i in shift:q[i]+=shift[i]
  done.add(i)
 for i in range(len(n)):fk(i)
 ii=[n.index(z+'足')for z in '左右']
 q+=root+loc[ii].mean(0)-q[ii].mean(0)
 err=max([0.]+[np.linalg.norm(q[i]-x)for i,x in leg_ex.items()])
 assert err<.002,err
 v=np.sum(w[:,:,None]*(q[ids]+np.einsum('vnij,vnj->vni',R[ids],p[:,None,:]-loc[ids])),axis=1)
 return v,q,err

def run():
 s=sequence(); audit=dict(sequence=s['file'].name,sequence_sha=sha(s['file']),frames=s['f'].tolist(),units='mm, +X left, -Y front, +Z up',method='BDEF1/2/4 at original joint lengths, neck rest Z=1386.6 mm. A0 shoulder trajectory relative to chest, matched arm directions, relative finger rotations, pelvis translation from mean hip delta. F140/150/160 two-link IK targets using A0 ankle displacement relative to each rest reference; foot orientation from A0. Other frames use leg rotations. Original cloth bones follow parent transforms, no jiggle, cloth simulation or game animation. PMX diffuse, bilinear vertex color samples, eye and hair shadow cards excluded, cutout alpha by triangle centre.',models={})
 for k in 'DX':
  m,c,f,stats=mesh(k)
  n=m['n'];landmarks={a:n.index(b)for a,b in [('spine','上半身'),('ribs','上半身1'),('chest','上半身2'),('neck','首'),('head','頭')]}
  for side,ch in [('R','右'),('L','左')]:
   for a,b in [('clavicle','肩'),('shoulder','腕'),('elbow','ひじ'),('wrist','手首'),('finger','中指１'),('hip','足'),('knee','ひざ'),('ankle','足首'),('toes','つま先')]:
    landmarks[a+side]=n.index(ch+b)
  vv=[];qq=[];dims={}
  for j,fr in enumerate(s['f']):
   v,q,err=retarget(m,s,j)
   assert np.isfinite(v).all()
   vv.append(v.astype('f'));qq.append(q[list(landmarks.values())].astype('f'))
   dims[str(fr)]=dict(ankle_target_error_mm=round(float(err),7),min=v.min(0).round(3).tolist(),max=v.max(0).round(3).tolist(),hipZ=round(q[26,2],3),wrist=q[65].round(2).tolist())
  tmp=D/f'refs{k}-writing.npz';file=D/f'refs{k}.npz'
  np.savez(tmp,v=vv,f=f,frames=s['f'],colors=c,part=m['part'],joints=qq,names=list(landmarks))
  tmp.replace(file)
  audit['models'][k]=dict(sha=m['sha'],title=m['title'],BDEF=m['cnt'],bones=len(n),vertices=len(v),triangles=len(f),materials=stats,bounds=dims)
  print(k,dims,flush=True)
 (V/'Audit/refs10.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':run()

def verify():
 s=sequence();bn={n:i for i,n in enumerate(s['bn'])}
 report=dict(sequence_sha=sha(s['file']),mode='Retargeted test frames only, no PMX engine, no physics, no collision response. Sole sample uses PMX rest Z below 130 mm on each side.',models={})
 assert report['sequence_sha']==json.loads((V/'Audit/refs10.json').read_bytes())['sequence_sha']
 for k in 'DX':
  path=D/f'refs{k}.npz';d=np.load(path)
  n={a:i for i,a in enumerate(d['names'])};j=d['joints'];v=d['v'];b=np.load(F/(k+'.npz'))
  assert np.array_equal(d['frames'],s['f']) and np.all(np.isfinite(v)) and d['f'].max()<v.shape[1] and d['f'].min()>=0
  assert d['colors'].shape==v.shape[1:] and d['colors'].dtype==np.uint8 and not np.isin(d['part'][d['f']],[4,8]).any()
  angles=[];variation=[];feet={}
  for side in 'RL':
   for a,bone,key in [('shoulder','elbow','UpperArm_1'),('elbow','wrist','Forearm_1'),('wrist','finger','Wrist')]:
    w=j[:,n[bone+side]]-j[:,n[a+side]];l=bn['DEF-'+key+'.'+side];x=s['t'][:,l]-s['h'][:,l]
    theta=np.arctan2(np.linalg.norm(np.cross(w,x),axis=1),(w*x).sum(1))*180/np.pi
    angles.append(float(theta.max()));variation.append(float(np.ptp(np.linalg.norm(w,axis=1))))
   foot=v[:,(b['p'][:,2]<130)&(b['p'][:,0]*(1 if side=='L'else -1)>0),2]
   feet[side]=foot.min(1).astype(float).round(6).tolist()
  delta=float(np.max(np.abs(((j[:,n['hipL']]+j[:,n['hipR']])/2.-(j[0,n['hipL']]+j[0,n['hipR']])/2.)-s['h'][:,bn['Root']])))
  assert max(angles)<.001 and max(variation)<.001 and delta<.001
  low={}
  for ix,fr in enumerate(s['f']):
   z=v[ix,:,2];pt=np.where(z<-1.)[0]
   if len(pt):
    driver=b['ids'][pt,b['ws'][pt].argmax(1)]
    low[str(fr)]=dict(count=len(pt),zmin=float(z.min()),bones=np.unique(b['n'][driver]).tolist())
  report['models'][k]=dict(file_sha=sha(path),sole_min_by_side_mm=feet,max_axis_error_deg=max(angles),max_arm_segment_length_change_mm=max(variation),max_pelvis_xyz_offset_error_mm=delta,below_minus_1_mm=low)
 (V/'Audit/refsVerify10.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':verify()
