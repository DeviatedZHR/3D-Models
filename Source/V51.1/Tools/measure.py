"""Check the final orthographic projection and source meshes without touching them."""
from cross import *
from PIL import Image
from pathlib import Path
import json,hashlib
a=D/'Audit'
def read(path):return json.loads(path.read_bytes())
def write(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2),'utf8')
ref=read(D/'MotionProbe/results.json')
s=np.load(D.parent/'V50.1/Blender/bridge.npz')
blank=src('B')
spec={}
for typ,root,ids in [('coat',D.parent/'V51/Review','MOABCX'),('look',D/'Review','D123')]:
 f=root/f'{typ}-0.webp'
 alpha=np.asarray(Image.open(f).getchannel('A'))>127
 for k,o in zip(ids,np.hsplit(alpha,len(ids))):
  if k not in 'ABC123':continue
  def w(y):
   row=o[y];assert row[407] and row[408]
   return int(np.argmin(row[408:])+np.argmin(row[407::-1]))
  waist,height=min((w(j),j)for j in range(361,410))
  layer=src(k);label=k if k in 'ABC' else 'D'+k
  stats=spec[label]={'waist_px':waist,'waist_row':height,'lower_waist_px':round(float(np.mean([w(j)for j in range(400,419)])),2),'underarm_void_px':int((~o[350:425,260:556]).sum()),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
  stats['vertical_slices_mm']={}
  for h in (1160.36,1125,1085,1050,950):
   st=stats['vertical_slices_mm'][str(h)]={}
   for angle,name in [(90,'side'),(180,'back'),(0,'front')]:
    hits={str(i):ray(section(layer,i,h),angle).tolist() for i in (972,975,946,944,940)}
    st[name]=hits
  if k in 'ABC':continue
  assert np.array_equal((layer[972]*.001).astype('f'),np.load(D/'Body/D.npy'))
  assert hashlib.sha256((T/f'fit-{k}.npz').read_bytes()).hexdigest()==ref['inputs'][label]
  stats['seam_max_mm']=float(max(np.linalg.norm(layer[i][j]-layer[m][n]) for i,j,m,n in s['joined']))
  for i in [974,975]:
   stats['anchor_'+str(i)+'_max_mm']=float(max(np.linalg.norm(layer[i][j]-layer[m][n])for j,m,n in s['anchors'+str(i)]))
  assert max(stats['seam_max_mm'],stats['anchor_974_max_mm'],stats['anchor_975_max_mm'])<.001
  def norm(p,i):
   x,y,z=p[i][F[i]].transpose(1,0,2);return np.cross(y-x,z-x)
  stats['normal_rotation_above_90deg_vs_B']={str(i):int(((norm(blank,i)*norm(layer,i)).sum(1)<0).sum())for i in layer if i in F and not np.array_equal(blank[i],layer[i])}
  g=ref['samples']['rest'][label]
  assert not g['pair_count'] and not any(g['layer_pairs'].values()) and not any(ref['self_static'][label].values())
  print(label,waist,stats['lower_waist_px'],'Large normal changes',[(i,n)for i,n in stats['normal_rotation_above_90deg_vs_B'].items()if n])
write(a/'comparison.json',spec)
write(D/'Mapping'/'seam-check.json',{'joins':len(s['joined']),'anchors':[len(s['anchors974']),len(s['anchors975'])],'by_variant':{k:{j:v for j,v in e.items()if j.endswith('_max_mm')}for k,e in spec.items()if len(k)>1}})
