"""Preflight D/X reference material slots, without external plugins or unpacking assets."""
from pathlib import Path
import re,hashlib,os,numpy as np,io,zipfile,struct,json,zlib
from collections import Counter
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
def slot_report(char,label):
 fp=str(np.load(ROOT/f'V52.9/Temp/ref/{char}.npz')['sha'])
 for pkg in (Path.home()/'Downloads').glob(f'*终末地*{label}*茶叶味香皂*.zip'):
  with zipfile.ZipFile(pkg) as z:
   pmx=next(n for n in z.namelist() if n.lower().endswith('.pmx'))
   data=z.read(pmx)
   if hashlib.sha256(data).hexdigest()==fp:break
 else:raise FileNotFoundError(label)
 r=io.BytesIO(data);assert r.read(4)==b'PMX '
 def read(t):return struct.unpack('<'+t,r.read(struct.calcsize('<'+t)))[0]
 def i():return read('i')
 def b():return read('B')
 ver=read('f');enc,ex,wv,tex,mt,bn,mb,rb=r.read(b())
 def string():return r.read(i()).decode('utf8' if enc else 'utf-16-le')
 def tid():return read({1:'b',2:'h',4:'i'}[tex])
 jp,en=string(),string();string();string()
 nv=i()
 for _ in range(nv):
  r.seek(32+16*ex,1)
  r.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[b()]+4,1)
 nf=i();r.seek(nf*wv,1);ts=[string().replace(chr(92),'/').removeprefix('./')for _ in range(i())]
 slots=[];imgs={}
 def token(s):return Path(s).stem.split('_')[-1]
 for idx in range(i()):
  name,english=string(),string()
  rgba=struct.unpack('<4f',r.read(16));r.seek(49,1)
  ti,si=tid(),tid();mode=b()
  common=bool(b());toon=b() if common else tid()
  string();tri=i()//3
  for val in [ti,si,-1 if common else toon]:assert val<0 or val<len(ts)
  slots.append(dict(slot=idx,name=name,english=english,triangles=tri,main=ts[ti] if ti>=0 else None,sphere=ts[si]if si>=0 else None,mode=mode,external_toon=ts[toon] if not common and toon>=0 else None,opacity=rgba[-1]))
 assert sum(x['triangles'] for x in slots)*3==nf
 with zipfile.ZipFile(pkg) as z:
  embeds=[n for n in z.namelist() if n.lower().endswith('.blend')]
  for n in z.namelist():
   if not n.lower().endswith('.png'):continue
   with z.open(n) as f:data=f.read(33)
   assert data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR'
   w,h,depth,col=struct.unpack('>IIBB',data[16:26])
   imgs[n]={'width':w,'height':h,'bits':depth,'color_type':col,'purpose_suffix':token(n),'ZIP_CRC':f'{z.getinfo(n).CRC:08x}'}
 consumed=sorted(set(x[k] for x in slots for k in ['main','sphere','external_toon'] if x[k]))
 missing=[n for n in consumed if n not in imgs]
 assert not missing
 role=[dict(name=n,**v)for n,v in imgs.items() if n.startswith('other tex/') and '_cloth_' in n and '_common_'not in n and '_aurora_'not in n]
 return dict(file=pmx,modelName=jp,pmxVersion=round(ver,2),sha256=fp,verified_V529=True,vertices=nv,triangles=nf//3,slot_count=len(slots),slots=slots,texture_table=ts,linked_images=consumed,other_png_count=sum(n.startswith('other tex/')for n in imgs),textures=imgs,actor_cloth=role,embedded_blend=embeds,missing=missing)
def candidates():
 addon_roots=[Path(os.environ['APPDATA'])/'Blender Foundation/Blender/5.3',Path('E:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/scripts')]
 download=Path.home()/'Downloads'
 found=[]
 pat=re.compile(r'character[ _-]?material[ _-]?bridge|mmd[ _-]?tools|材质桥|终末地.*材质|(?:小刻|管理员).*\.blend$|CMB_[Rr]eport',re.I)
 for idx,base in enumerate([*addon_roots,ROOT,download]):
  if not base.exists():continue
  for cur,dirs,files in os.walk(base):
   if idx==3:dirs[:]=[d for d in dirs if re.search('材质|模型|终末地|小刻|管理员|[Bb]lender|[Cc][Mm][Bb]',d)]
   for n in dirs+files:
    if pat.search(n):found.append(dict(scope=['profile53','app53','model','downloads_filtered'][idx],name=n))
 return found
if __name__=='__main__':
 q={c:slot_report(c,r)for c,r in [('D','女管理员'),('X','小刻')]}
 for k,v in q.items():print(k,v['modelName'],v['slot_count'],len(v['linked_images']),v['other_png_count'],v['vertices'],v['triangles'],[x['name']for x in v['slots']])
 q['file_matches']=candidates()
 print('filtered matches',q['file_matches'][:10]);(R/'pmx_slots.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')

