import numpy as np,sys,json,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1];u=r/'Temp';a=r/'Audit'
sys.path.insert(0,str(r.parent/'V53.6/Tools'))
from ctx536 import k,pc,scut
J=lambda f:json.loads((a/f).read_text('utf8'))
read=lambda n:np.load(u/(n+'.npy'),mmap_mode='r')
P=[read(n)for n in ['W0','W1']]
B=[np.load(u/(n+'_bones.npz'))for n in ('W0','W1')]
vref=np.load(r.parent/'V53.7/Temp/K2.npy',mmap_mode='r')
def lens(a):return np.linalg.norm(a,axis=-1)
oldmax=max(float(lens(P[0][i]-vref[i]).max())for i in range(172))
print('W0 K2',oldmax)
bt=[b['heads'][:,[list(b['names']).index('DEF-Knee_1.'+x)for x in ('L','R')]]for b in B]
source=[b['src_heads'][:,[list(b['src_names']).index(x+'ひざD')for x in '左右']]for b in B]
knees=np.stack([lens(p[:,pc+np.array([2314,9191])]-b)for p,b in zip(P,bt)])
act=J('native538.json')
h=hashlib.sha256(next((r/'Blender').glob('*.blend')).read_bytes()).hexdigest()
assert h==act['sha256']
rep=dict(filehash=h,ref_diff=oldmax,kneepivot=float(lens(bt[0]-bt[1]).max()),sourcepivot=float(lens(source[1]-bt[1]).max()),knee=knees.round(3).tolist(),neutral=float(lens(P[0][[0,171],pc:scut]-P[1][[0,171],pc:scut]).max()),parts={},native=[act['trials'][n]['summary']for n in ('W0','W1')])
print({k:v for k,v in rep.items() if k not in ('knee','native')},knees[:,160])
coat=[np.load(u/(n+'_coat.npz'))for n in ('W0','W1')]
for tag,n,mode in [('blue','0940','front'),('inner','Dress','front'),('left','0938','all'),('right','0939','all'),('skirt','Dress','hem'),('outer','0940','hem'),('knee','skin','leg')]:
 if n=='0940':points=[q['p'] for q in coat];f=coat[0]['f'][0]
 elif n=='skin':points=[p[:,pc:scut]for p in P];f=k.T
 else:
  idx=np.flatnonzero(k.lab==n);points=[p[:,idx[0]:idx[-1]+1]for p in P];f=k.F[k.fl==n]-idx[0]
 edges=k.edges(f);ref=points[0][0];x,y,z=ref[edges].mean(1).T
 mask=lens(ref[edges[:,0]]-ref[edges[:,1]])>(1 if mode=='leg'else 2)
 if mode=='leg':mask&=((ref[edges,2]>505)&(ref[edges,2]<640)).all(1)
 if mode=='front':mask&=(z>1150)&(z<1330)&(abs(x)<138)&(y<-75)
 if mode=='hem':mask&=z<1070
 for t in points:mask&=lens(t[0,edges[:,0]]-t[0,edges[:,1]])>.8
 e=edges[mask]
 table=[]
 for p in points:
  l=lens(p[:,e[:,0]]-p[:,e[:,1]]);ratio=l/l[0]
  s=np.stack([np.percentile(ratio,99,axis=1),ratio.max(1),np.mean(ratio>1.25,1)*100,np.mean(np.maximum(ratio-1.25,0)**2,1),np.mean(np.maximum(.75-ratio,0)**2,1)],1)
  table.append(s)
 table=np.array(table);rep['parts'][tag]=dict(edges=len(e),max99=table[:,:,0].max(1).round(4).tolist(),peak=table[:,:,1].max(1).round(4).tolist(),frames=table.round(6).tolist())
 print(tag,len(e),table.max(1).round(4).tolist(),table.mean(1).round(5).tolist())
rep['fields']=['p99','max','percent_edges_above_1.25','mean_square_excess_above_1.25','mean_square_deficit_below_0.75']
(a/'metrics538.json').write_text(json.dumps(rep,ensure_ascii=False),'utf8')
