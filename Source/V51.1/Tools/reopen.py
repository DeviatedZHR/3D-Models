import sys,bpy,numpy as np,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1]
path=D/'Blender/V51.1-三套试衣.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
bs=bpy.data;assert len(bs.scenes)==2 and len(bs.actions)==0 and len(bs.armatures)==0
main,extra=list(bs.scenes)
def coords(ob):
 q=np.empty((len(ob.data.vertices),3),'f')
 ob.data.vertices.foreach_get('co',q.ravel())
 return q
def group(sc):
 gs=sorted([x for x in sc.objects if x.type=='EMPTY'],key=lambda x:x.location.x)
 assert len(gs)==4
 return gs
out={'sha256':sha(path),'scene':main.name,'layers':extra.name,'models':{}}
trims=np.load(D/'Temp/trims.npz')
for k,g in zip('D123',group(main)):
 ps=np.load(D/'Temp'/('fit-'+('1'if k=='D' else k)+'.npz'))
 errs=[];objects=0;new=0
 for o in g.children:
  assert o.type=='MESH'
  suffix=o.name.split(' / ')[-1]
  if suffix.isdigit():
   i=int(suffix)
   target=ps[f'Game_{i:04d}'];objects+=1
  else:
   tag={'银边 · 左':'D2_R','银边 · 右':'D2_L','V 形束腰片':'D3_Yoke','菱形扣':'D3_Clasp'}[suffix];target=trims[tag+'_p'];new+=1
  errs.append(float(abs(coords(o)-target).max())*1e3)
 assert max(errs)<1e-3
 if k!='D':assert objects==len(ps.files)-1,(objects,len(ps.files))
 out['models'][k]=dict(count=objects,trim=new,error_mm=max(errs))
for g in group(extra):
 o=next(ob for ob in g.children if len(ob.data.vertices)==18319)
 assert np.array_equal(coords(o),np.load(D/'Body/D.npy'))
for role in ('game','master'):
 assert json.loads((D/f'Editable/{role}-inspect.json').read_bytes())['protected_ok']
 out[role]=sha(D/f'Editable/{role}.blend')
print(out)
(D/'Audit/reopen.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
