from pathlib import Path
import hashlib,shutil,zipfile,json,sys,re,subprocess
from page import build
p=Path(__file__).resolve().parent;root=p.parents[1];q=p/'package'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(n):return json.loads((p/(n+'.json')).read_text('utf8'))
def take(src,dest):
 dest=q/dest;dest.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(p/src,dest)
assert 'DONE candidate' in (p/'candidateqa.log').read_text('utf8')
subprocess.run([sys.executable,'-X','utf8',str(p/'report.py')],check=True,stdout=subprocess.DEVNULL)
a=read('result')
assert a['major_hits']==0 and a['return_mm']<.01 and a['thumb_mm']==0
assert sha(root/'基石少女-v36-正式绑定.blend')==a['sha256']
build()
take('candidate.blend','master.blend');take('motion.mp4','motion.mp4')
take(root/'References/Keystone_MMD_Original/白毛少女/README_使用说明.txt','README_使用说明.txt')
for k in ['fit','review','angles','poses','details']:take('plates/'+k+'.png','plates/'+k+'.png')
for name in ['binding','contacts','secondary','A-pose','sequence']:take(name+'.csv','QA/'+name+'.csv')
for name in ['result','verification','source_signature','candidate_signature','candidate_qa','candidate_bvh','candidate_bones','candidate_objs','candidate_edges','candidate_path','finalsecondary','stress','angles','adjustment','motion','v35_objs','v35_bones','arms/old','direct','fit_actual','shoulder','bind','tip','aux','pants','seams','refs','prior','encoded']:
 take(name+'.json','QA/'+name.replace('candidate','V36').replace('arms/','')+'.json')
for k in ['checkfinal','candidateqa','fullmore','stressfinal']:take(k+'.log','QA/'+k+'.log')
for n in ['f0001','f0137','f0149','f0161','f0169','f0207','f0345','f0369','f0385']:take('views/motion/'+n+'.png','keyframes/'+n+'.png')
for n in ['edit','plates','grid','render','movie','qa','fullmore','checkfinal','stressfinal','report','build','polish','audit','hair','aux','arms/apply','arms/patch','arms/rigid','arms/corner2','arms/grip','fit/apply','fit/neck','fit/pants','motion/apply','motion/fixrest']:
 x=n+('.ps1'if n in ('plates','grid')else '.py')
 take(x,'制作记录/'+x)
for n in ['fit/ps.npy','fit/fit.npz','fit/fit.json']:take(n,'制作记录/'+n)
take('说明.txt','说明.txt')
take('isolated.log','QA/isolated.log')
check=read('encoded')
assert check['decoded']==385 and check['fps']==24
assert (q/'index.html').stat().st_size<300000
print('BUILD',q)
for f in q.rglob('*'):
 if f.is_file():assert f.stat().st_size>0
manifest=''.join(sha(f)+'  '+f.relative_to(q).as_posix()+'\n' for f in sorted(q.rglob('*')) if f.is_file()and f.name!='SHA256SUMS.txt')
(q/'SHA256SUMS.txt').write_text(manifest,'utf8')
z=root/'基石少女-v36-独立归档.zip'
with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as out:
 for f in sorted(q.rglob('*')):
  if f.is_file():out.write(f,f.relative_to(q).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ['.png','.blend','.mp4']else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(z)as f:
 assert f.testzip()is None
 for line in manifest.splitlines():
  d,n=line.split('  ',1);assert hashlib.sha256(f.read(n)).hexdigest()==d,n
 print('Verified',z.name,z.stat().st_size,len(f.namelist()),sha(z))
