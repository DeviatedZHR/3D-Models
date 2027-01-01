from pathlib import Path
import zipfile,json,hashlib,sys,re
p=Path(__file__).resolve().parent;root=p.parents[1]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(n):return json.loads((p/(n+'.json')).read_text('utf8'))
a=read('qa');m=read('videoqa');test=read('lids/safe')
assert sha(root/'基石少女-v36-正式绑定.blend')==a['v36'] and sha(root/'基石少女-v37-表情与注视.blend')==sha(p/'master.blend')==a['sha256']
assert m['count']==264 and sha(p/'motion.mp4')==m['sha256'] and (sha(root/'基石少女-v37-连续表情演示.mp4')==m['sha256'])
assert not test['issues'] and test['tested']==289
assert all(not x for x in a['diff'].values()) and not sum(a['pairs'].values()) and not a['invalid_drivers']
assert max(max(t.values())for t in a['world_mm'].values())==0
files={k:p/k for k in ('master.blend','motion.mp4','index.html','README.txt')}
files['README_使用说明.txt']=root/'References/Keystone_MMD_Original/白毛少女/README_使用说明.txt'
for k in ['qa.json','features.json','performance.csv','videoqa.json','lids/safe.json','lids/mirror.json','light/test.json','verify.log']:
 files['QA/'+k]=p/k
for k in ('final','old','rig','probe'):
 for f in sorted((p/'views'/k).glob('*.png')):files[f.relative_to(p).as_posix()]=f
for k in ['expressions.jpg','blink.jpg','light.jpg','angles.png']:
 files['plates/'+k]=p/'plates'/k
for k in re.findall(r'(?:src|href)="([^"]+)"',(p/'index.html').read_text('utf8')):assert k in files,k
print('size',round(sum(f.stat().st_size for f in files.values())/1024**2,2),len(files))
arch=root/'基石少女-v37-独立归档.zip'
h={k:sha(f)for k,f in files.items()}
with zipfile.ZipFile(arch,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1)as z:
 for k,f in files.items():z.write(f,k)
 z.writestr('SHA256.txt',''.join(a+'  '+k+'\n'for k,a in h.items()))
with zipfile.ZipFile(arch) as z:
 assert z.testzip()==None and all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in h.items())
 print(len(z.namelist()),sha(arch),arch.stat().st_size)
