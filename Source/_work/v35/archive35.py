from pathlib import Path
import hashlib,json,sys,shutil,zipfile
from PIL import Image
p=Path(__file__).resolve().parent
root=p.parents[1];q=p/'package';q.mkdir(exist_ok=True)
def take(n,out=None):
 src=p/n;dst=q/(out or n)
 dst.parent.mkdir(exist_ok=True,parents=True)
 if src.is_dir():shutil.copytree(src,dst,dirs_exist_ok=True)
 else:shutil.copyfile(src,dst)
for n in ['说明.txt','master.blend','index.html','plates','web/view.html','web/comparison.html','web/说明.txt','web/comparison.json','web/webQA.json','hair/review.json','hair/说明.txt']:take(n)
for n in ['V34','V35','V34_C','V35_C','V34_N','V35_N','V34_R','V35_R','PMX','Perlica','layer','orbit','beauty']:take('views/'+n)
for n in ['preservation.json','review.json','light.json','changes.json','garment.json','final.json','eyes/check_upper.py','eyes/proof.json','verify_light.py','contact.py','validation.py','layercheck.py','layer.py']:take(n,'QA/'+n)
take(p.parent/'v34/final.json','QA/base.json')
(q/'eyes_test.txt').write_text((p/'eyes_test.log').read_text('utf8').split('\n',1)[1],encoding='utf8')
take(root/'References/Keystone_MMD_Original/白毛少女/README_使用说明.txt','README_使用说明.txt')
def sha(s):return hashlib.sha256(s).hexdigest()
def read(f):return json.loads((q/f).read_text('utf8'))
rep=read('QA/preservation.json');ver=rep['V35'];cc=read('QA/final.json');prior=read('QA/base.json')
web=read('web/webQA.json')
assert ver['sha256']==sha((q/'master.blend').read_bytes())==cc['file']==read('QA/light.json')['sha256']==read('QA/changes.json')['sha256']==web['model_sha256']
assert prior['file']==rep['V34']['sha256']
assert not ver['ext'] and not ver['linked_libraries'] and len(ver['images'])==4
assert ver['bone_signature']==rep['V34']['bone_signature'] and not any(rep['differences'][x] for x in ['outfit','shape_keys','pose_controls','other_scene_names'])
assert not any(cc[k] for k in ['hair_skin','hair_cloth','clothes_skin','metal_body','hair_hair','tape_skin'])
assert len(list(q.rglob('*.png')))==223
assert sha((q/'web/view.html').read_bytes())==web['preview_sha256']
assert sha((q/'web/comparison.html').read_bytes())==web['comparison_sha256']
assert 'PASS orbital geometry' in (q/'eyes_test.txt').read_text('utf8')
assert len(list((q/'views/orbit').glob('*.png')))==48
for im in q.rglob('*.png'):
 with Image.open(im) as a:a.verify()
files=sorted([f for f in q.rglob('*') if f.is_file() and f.name!='SHA256.txt'])
sums={f.relative_to(q).as_posix():sha(f.read_bytes()) for f in files}
(q/'SHA256.txt').write_text(''.join(h+'  '+f+'\n'for f,h in sums.items()),encoding='utf8')
print('validated',len(files),'files',sum(f.stat().st_size for f in files),flush=True)
if 'deliver' in sys.argv:
 target=root/'基石少女-v35-独立归档.zip'
 with zipfile.ZipFile(target,'x') as z:
  for f in [q/'SHA256.txt']+files:
   n=f.relative_to(q).as_posix()
   z.write(f,n,compress_type=zipfile.ZIP_STORED if f.suffix.lower()in ('.png','.blend') else zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(target)as z:
  assert z.testzip()is None
  assert len(z.namelist())==len(sums)+1
  for file,h in sums.items():assert sha(z.read(file))==h
 print('archive checks OK',target,target.stat().st_size,flush=True)
