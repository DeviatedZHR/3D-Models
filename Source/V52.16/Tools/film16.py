"""V52.16 direct evaluated mesh playback. One independent camera projection per frame."""
import os,sys,json,time
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
R=Path(__file__).resolve().parents[1];U=R/'Temp';O=R/'Review/Film';O.mkdir(exist_ok=True)
os.environ['NUMBA_CACHE_DIR']=str(U/'filmNumba')
import numpy as np
import raster16 as ras
import cv2
cv2.setNumThreads(1)
W,H=330,450
def angle(f):
 s=min(max((f-110)/30,0.),1.)
 return round(65*s*s*(3-2*s),5)
def ref(k,d):
 sys.path.insert(0,str(R.parent/'V52.11/Tools'))
 import refs11 as rr
 m=dict(np.load(rr.F/(k+'.npz')))
 m['n']=m['n'].tolist()
 assert np.array_equal(m['part'],d['part'])
 s=dict(np.load(U/'filmSeq.npz'))
 s['f'][131:170]=140  # select the same IK branch also between the lower-body key poses
 bn=s['bn'].tolist()
 def hip(j):return np.mean([s['h'][j,bn.index('DEF-Thigh_1.'+b)]for b in 'LR'],axis=0)
 hip0=np.mean([m['loc'][m['n'].index(b+'足')] for b in '左右'],axis=0)
 targets=[]
 for j in range(131,170):
  for label,side in [('左','.L'),('右','.R')]:
   h,a,b=[m['loc'][m['n'].index(label+n)] for n in ['足','ひざ','足首']]
   foot=bn.index('DEF-Foot'+side)
   root=hip(j)-hip(0)
   dh=root+(s['r'][j,bn.index('DEF-Spine')]-np.eye(3))@(h-hip0)
   goal=b-h+s['h'][j,foot]-s['h'][0,foot]-dh
   l=np.linalg.norm(goal)
   L=np.linalg.norm(a-h);M=np.linalg.norm(b-a)
   dst=np.clip(l,abs(L-M)+1e-4,L+M-1e-4)
   if abs(l-dst)>1e-5:
    targets.append([j,label,float(l-dst)])
    s['h'][j,foot]+=goal*(dst/l-1.)
 err={};frames=d['frames'].tolist()
 v=np.lib.format.open_memmap(U/f'film{k}.npy',mode='w+',shape=(171,len(m['p']),3),dtype=np.float32)
 for j in range(171):
  p,q,e=rr.retarget(m,s,j)
  v[j]=p
  if j in frames:
   z=float(abs(v[j]-d['v'][frames.index(j)]).max());err[str(j)]=z
   assert z<.001,(k,j,z)
 v.flush()
 (U/f'film{k}.source.json').write_text(json.dumps(dict(trial=k,ik_clamp_mm=targets,checked_mm=err)),encoding='utf8')
 print('ref',k,targets,err,flush=True)
def main(k):
 start=time.time();d=ras.load(k);ff=d['f']
 if k in 'DX'and 'reuse'not in sys.argv:ref(k,d)
 v=np.load(U/f'film{k}.npy',mmap_mode='r')
 assert len(v)==171 and np.isfinite(v).all()
 for j,p in zip(d['frames'],d['v']):assert np.max(abs(v[j]-p))<.001,(k,j)
 d['v']=v;d['frames']=np.arange(171)
 info=json.loads((U/f'film{k}.source.json').read_bytes())
 stat=ras.statistics(d,k)
 for label in ['torso','lower']:
  info['n_'+label]=stat[label]['n'];info[label]=[stat[label]['frames'][j][1] for j in range(1,171)]
 msk=np.isin(d['labels'],ras.clothlist(k))[ff].all(1)
 cloth=ff[msk]
 base=ras.stress(v[1],cloth)
 col=np.tile(np.array([126,142,160],'f'),(len(ff),1))
 colors=np.array([[64,125,152],[57,183,162],[251,214,117],[243,141,65],[223,57,61]],'f')
 if k in ('C0','C1','C2','C3'):
  fs=np.load(U/f'tris{k}.npy',mmap_mode='r')
 info['size']=0;info['touch']=[]
 for j in range(1,171):
  p=v[j]
  if k in ('C0','C1','C2','C3'):
   ff=fs[j];cloth=ff[msk];base=ras.stress(v[1],cloth)
  rat=np.where(base>2.,ras.stress(p,cloth)/base,1.).max(1)
  col[msk]=colors[np.searchsorted(np.array([1.12,1.25,1.5,2.],'f'),rat,side='right')]
  im=ras.render(p,ff,angle(j),2070,W,H,(0,0,945),'heat',facecolors=col)
  if im[[0,-1],:,3].any() or im[:,[0,-1],3].any():info['touch'].append(j)
  if 'local' in sys.argv:
   bodyparts=['0972','0973','Dress','0937','0938','0939','0940','0943','0974','0935','0936','0941','0942','0000','0954','0958','0955','0956']
   armset=ff[np.isin(d['labels'],bodyparts)[ff[:,0]]]
   ctr=d['joints'][0,d['names'].tolist().index('shoulderL')].copy()
   if j>130:ctr[2]+=v[j,d['labels']=='0010',2].min()-v[1,d['labels']=='0010',2].min()
   ctr+=np.array([14,0,-96])
   zoom=ras.render(p,armset,-24,520,424,424,ctr,'clay',aa=2)
   assert cv2.imwrite(str(O/f'{k}Z-{j}.webp'),cv2.cvtColor(zoom,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,85])
  if 'local' in sys.argv:
   sel=['0939','0942','0936','0956']
   ix=np.isin(d['labels'],sel);tri=ff[ix[ff[:,0]]]
   mid=(p[d['labels']=='0942'].min(0)+p[d['labels']=='0942'].max(0))*.5
   swatch=np.empty((len(p),3),'f');swatch[:]=[70,95,160]
   swatch[d['labels']=='0936']=[238,231,246];swatch[d['labels']=='0942']=[51,62,119];swatch[d['labels']=='0956']=[248,206,136]
   cuff=ras.render(p,tri,-55,286,356,356,mid,'wear',cols=swatch,aa=2)
   assert cv2.imwrite(str(O/f'{k}W-{j}.webp'),cv2.cvtColor(cuff,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,86])
  if k in ('C0','C1','C2','C3') and 'zoom'in sys.argv:
   if j<131:
    origin=(-135,0,1295);a=-34;size=570
   else:
    origin=(0,-80,845-221*(1-abs(160-j)/10) if j>=150 else 845);a=148;size=790
   zoom=ras.render(p,ff,a,size,816,658,origin,'heat',facecolors=col)
   assert cv2.imwrite(str(O/f'{k}Z-{j}.webp'),cv2.cvtColor(zoom,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,88])
  path=O/f'{k}-{j}.webp'
  assert im[:,:,3].max()==255 and cv2.imwrite(str(path),cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,85])
  info['size']+=path.stat().st_size
  if j%50==0:print(k,j,round(time.time()-start,1),flush=True)
 (U/f'film{k}.json').write_text(json.dumps(info),encoding='utf8')
 print('complete',k,info['touch'],info['size'],round(time.time()-start,1),flush=True)
def join():
 out=dict(frames=list(range(1,171)),angles=[angle(j)for j in range(1,171)],w=W,h=H,models={})
 for k in ['C0','C1','C2','C3','D','X']:
  info=json.loads((U/f'film{k}.json').read_bytes());out['models'][k]=info
  if k in 'DX':
   for j in out['frames']:assert (O/f'{k}-{j}.webp').is_file()
   continue
  v=np.load(U/f'film{k}.npy',mmap_mode='r');d=ras.load(k)
  info['source']=json.loads((U/f'film{k}.source.json').read_bytes())
  info.pop('blend',None)
  for j,p in zip(d['frames'],d['v']):assert np.max(abs(v[j]-p))<.001,(k,j)
  info['sole_min_mm']=[round(float(val),3)for val in v[1:,v[0,:,2]<100,2].min(1)]
  for j in out['frames']:
   im=cv2.imdecode(np.frombuffer((O/f'{k}-{j}.webp').read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
   assert im.shape==(H,W,4) and im[:,:,3].max()==255 and im[:,:,3].min()==0,(k,j)
  measurements=R/f'Audit/strain{k}.json'
  if measurements.exists():
   sample=json.loads(measurements.read_bytes())
   for channel in ['torso','lower']:
    for j,value in sample[channel]['frames'].items():
     if int(j):
      assert abs(value[1]-info[channel][int(j)-1])<0.001,(k,j,channel)
  assert len(info['torso'])==170 and len(info['lower'])==170
  assert info['size']==sum((O/f'{k}-{j}.webp').stat().st_size for j in out['frames'])
 out['notes']='Each frame is projected from evaluated geometry. D and X are cached aligned references from V52.14, animated with two-link leg IK on frames 131–169. No physics. Percentages of unique edges above 2x their own F1 length, excluding baseline edges <=2 mm. Same sampling as strain by model. Sole minima use vertices under 100 mm in F0. Touch lists any frames with geometry at image perimeter.'
 (R/'Audit/film16.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
 print(sum(x['size'] for x in out['models'].values()))
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='join':join()
  elif k not in ('zoom','reuse','local'):main(k)
