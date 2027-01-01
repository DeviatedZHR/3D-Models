"""Local offline companion for a freshly extracted V40 archive. Does not need prior work dirs."""
import sys,os,hashlib,shutil,json,zipfile,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent
names=["基石少女-V40-制作母版.blend","基石少女-V40-游戏运行版.blend","基石少女-V40-Unity导出包.zip","基石少女-V40-参考模型技术分析.html","基石少女-V40-游戏化改造验收.html","基石少女-V40-连续动作对照.mp4","基石少女-V40-Unity迁移说明.md","基石少女-V40-独立归档.zip"]
p=r/'_work/v40'
def check():
 for line in (r/'SHA256.txt').read_text('utf8').splitlines():
  h,fn=line.split('  ',1)
  f=r/fn
  if not f.is_file()or hashlib.file_digest(f.open('rb'),'sha256').hexdigest()!=h:raise ValueError('Changed or missing: '+fn)
 print('V40 verified')
if __name__=='__main__':
 check()
 requested=sys.argv[1] if len(sys.argv)>1 else 'check'
 if requested=='check':sys.exit()
 if requested not in ('reimport','rebuild'):sys.exit('Usage: python portable.py [check|reimport|rebuild]')
 exe=os.getenv('BLENDER_EXE') or shutil.which('blender')
 if not exe:raise SystemExit('Set BLENDER_EXE to the Blender executable')
 if (r/'scratch').exists():raise SystemExit('Use a fresh extraction. Existing scratch is kept.')
 v=r/'scratch/_work/v40'
 shutil.copytree(p,v)
 for file in names[:2]:shutil.copyfile(r/file,v.parents[1]/file)
 shutil.copyfile(r/names[1],v/'fitR.blend')
 def bl(s,*args):
  subprocess.run([exe,'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','6','--python-exit-code','1','-P',s+'.py','--',*args],cwd=v,check=True)
 def py(s,*args):subprocess.run([sys.executable,s+'.py',*args],cwd=v,check=True)
 if requested=='reimport':
  with zipfile.ZipFile(r/names[2])as z:z.extractall(v)
  (v/'Keystone').rename(v/'unity')
 else:
  # Only read existing fixed master. Its clothing corrections are already evaluated.
  for fn in ['sample.py','jaw.py']:
   a=(v/fn).read_text('utf8').replace('*-V39.6-*.blend',names[0]).replace('*39.6*.blend',names[0])
   (v/fn).write_text(a,'utf8')
  for name in ['hold.npz','cloth97.npz']:
   with zipfile.ZipFile(v/'extra/runtime.zip')as z:z.extract('_work/v40/extra/'+name,v.parents[1])
  bl('sample');bl('template');py('fit');shutil.copyfile(v/'trial.npz',v/'fit.npz')
  py('transfer');bl('build','fit');bl('build','transfer');bl('lod');bl('jaw')
  (v/'unity/Textures').mkdir(parents=True,exist_ok=True)
  bl('bake');bl('export','full');bl('export','clips');bl('export','transfer');bl('export','lod')
 for tag in ['Keystone','Full','Keystone_LOD1']:bl('importqa',tag)
 bl('verify');bl('relink');bl('stills','Check','standing','face,front,eyes')
 if requested=='rebuild':bl('clipsqa')
 doc=json.loads((v/'round.json').read_text())
 print('Worst FBX vertex error mm',max(i[1]for i in doc['frames'].values()))
 print('See',v)

