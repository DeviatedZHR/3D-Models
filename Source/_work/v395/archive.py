"""Assemble a self-contained private distribution. Never change earlier projects."""
import sys,hashlib,zipfile,json
from pathlib import Path
p=Path(__file__).resolve().parent;v=p.parent/'v385';root=p.parents[1];N=json.loads((p/'names.json').read_text())
tmp=p/'private-start.zip';ledger={}
def push(path,alias=None):
 path=Path(path);path=path if path.is_absolute() else p/path
 name=alias or path.relative_to(root).as_posix()
 assert not name in ledger and path.is_file(),(name,path)
 sha=hashlib.sha256()
 with path.open('rb')as f:
  for block in iter(lambda:f.read(1<<21),b''):sha.update(block)
 ledger[name]=sha.hexdigest()
 z.write(path,name,compress_type=zipfile.ZIP_STORED if path.suffix.lower() in ('.blend','.mp4','.jpeg','.png','.jpg','.npz') else zipfile.ZIP_DEFLATED)
if sys.argv[1]=='start':
 with zipfile.ZipFile(tmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  push(root/N[0],N[0]);push(p/'README.md','README.md')
  for name in ['B.blend','studio2.blend','actions.json','rig.json','retarget.py','compose.py','bvh385.py','library385.py','sole.py','heel.py','contact/garments.py','contact/actual.py','intro.txt','spans.json','plant.npy','heel.npy','shoe.npz']:
   if (v/name).is_file():push(v/name)
  for d in ['data','clips']:
   for f in sorted((v/d).rglob('*')):
    if f.is_file()and f.suffix.lower() in ('.py','.md','.json','.txt','.bvh','.npz'):push(f)
  push(next((root/'References/Keystone_MMD_Original').rglob('README_使用说明.txt')),'credits/README_使用说明.txt')
  for s in 'common assemble sample solver clearance build gpu wind bake render samplecloth pressure original-pressure install elbow master side refine finish replay audit parity metrics cards.ps1 edit detail align refresh verify_frames speed framecheck report review.template review.tail plates.ps1 names.json archive probe arm/adapt arm/compress arm/check lap/adapt lap/garments lap/hip lap/patch lap/capture lap/make lap/support lap/gait lap/METHOD.md hand/adapt hand/satin hand/satincheck hand/release hand/releasecheck hand/second hand/fourth hand/releasefit hand/support hand/solve hand/flat hand/palmscan hand/flatfit hand/flattest hand/auditA hand/reportA hand/CONTACT.md sk/sim trim/sim wing/sim'.split():
   push(s if Path(s).suffix else s+'.py')
  for s in 'anchorB anchorC anchorD spans v38accept shoulder response2 groups hair hairTrace clearance live_build wing/wing_diagnostics sk/cache trim/dynamics auditB auditC auditA measures series replay_verify pelica324 pelica988 arm/check arm/sweep hand/satin hand/flatcheck hand/release_check hand/auditA hand/auditA_summary lap/support_base_patch lap/gait_check lap/shoe_base'.split():
   push(s+'.json')
  for s in 'intro.txt perframe.csv groundA.npz groundB.npz groundC.npz pole.npy guide.npz haircache.npz response2.npz responses.npz sides.npz unlock.npy hand/controls.npy hand/flat.npy hand/release.npz lap/thigh.npz'.split():push(s)
  for f in sorted((p/'arm/hold').glob('*')):
   if f.suffix.lower()in ('.md','.png','.py','.sha256','.json'):push(f)
  push(p/'hand/Flat/hand1000.png')
 (p/'ledger.json').write_text(json.dumps(ledger,ensure_ascii=False),'utf8')
 print('base',len(ledger),tmp.stat().st_size)
else:
 ledger=json.loads((p/'ledger.json').read_text('utf8'))
 assert not (root/N[4]).exists()
 with zipfile.ZipFile(tmp,'a',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for name in N[1:4]:push(root/name,name)
  for s in 'framecheck.json speed.json renderQA.json cut.json'.split():push(s)
  for f in sorted((p/'boards').glob('*.jpg')):push(f)
  z.writestr('manifest.sha256',''.join(f'{x}  {n}\n'for n,x in ledger.items()))
 with zipfile.ZipFile(tmp)as z:
  assert len(z.namelist())==len(ledger)+1
  for name,val in ledger.items():
   sha=hashlib.sha256()
   with z.open(name)as f:
    for block in iter(lambda:f.read(1<<21),b''):sha.update(block)
   assert sha.hexdigest()==val,name
 print('verified',len(ledger),tmp.stat().st_size)
 tmp.rename(root/N[4])
