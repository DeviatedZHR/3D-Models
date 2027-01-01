"""V50.1 Blender local derivation, compact frame playback and numerical checks."""
from pathlib import Path
import sys,os,json,hashlib,argparse,subprocess,shutil
import numpy as np
D=Path(__file__).resolve().parent
V=D.parent
S=V.parent/'V50'
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def go(exe,name,params):
 e=os.environ.copy();e.update(TEMP=str(D),TMP=str(D),TMPDIR=str(D),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
 subprocess.run([exe,'-b','--factory-startup','--offline-mode','--disable-autoexec','-t','3','--python-exit-code','1','-P',str(D/name),'--',*params],env=e,cwd=D,check=True)
def bridge():
 g=read(S/'Rig/cloth50.json')
 j=read(S/'Model/Web/garments50.json')
 patch=dict(np.load(V/'patch.npz'))
 faces=[937,938,939,940,943,946,947,974,975]
 def index(k):
  if k<974:return np.asarray(g['mapping'][str(k)],int)
  return np.arange(len(j[k-974]['anchors']))
 def map_global(p):
  for k,(a,b) in g['ranges'].items():
   if a<=p<b:return int(k),int(index(int(k))[p-a])
  raise KeyError(p)
 vals={}
 summary={'version':'V50.1','source_mapping_sha256':sha(S/'Rig/cloth50.json'),'source_seam_sha256':sha(S/'Rig/seams50.json'),'patch_sha256':sha(V/'patch.npz'),'camera_sha256':sha(V/'Browser/camera.json'),'panels':{}}
 for k in faces:
  ix=index(k)
  changed=patch.get('id'+str(k),np.empty(0,'i'))
  vals['map'+str(k)]=ix
  vals['patchToBlender'+str(k)]=ix[changed]
  summary['panels'][k]={'web_vertices':len(ix),'blend_vertices':len(np.unique(ix)),'edited_web':len(changed),'edited_blend':len(np.unique(ix[changed]))}
 vals['joined']=np.asarray([(*map_global(a),*map_global(b)) for a,b in j[0]['seamPairs']],int)
 for p in [974,975]:
  vals['anchors'+str(p)]=np.asarray([(i,*map_global(a))for i,a in enumerate(j[p-974]['anchors'])if a>=0],int)
 assert [len(vals[a])for a in ['joined','anchors974','anchors975']]==[231,43,24]
 np.savez_compressed(D/'bridge.npz',**vals)
 summary['bridge_sha256']=sha(D/'bridge.npz')
 write(D/'bridge.json',summary)
def check():
 result={}
 for role in ['game','master']:
  build=read(D/(role+'-build.json'))
  locked=read(D/(role+'-locked.json'))
  assert locked['protected_ok'] and locked['candidate']==build['sha256']
  assert build['sha256']==sha(D/(role+'.blend')) and build['patch_sha256']==sha(V/'patch.npz')
  r=read(D/'Render'/(role+'-shots.json'));assert r['sha']==build['sha256']
  f=r['frames']
  for name,a in f.items():
   assert a['frame_sha']==sha(V/'Frames'/(name+'.npz'))
   if a.get('image_sha'):assert a['image_sha']==sha(D/'Render'/(role+'-'+name+'.png'))
  def metric(k):return max(max(a[k].values())for a in f.values())
  def seam(k):return max(max(p['max_mm'] for p in a[k].values())for a in f.values())
  result[role]=dict(raw_max_mm=metric('native_mm'),posed_max_mm=metric('final_mm'),raw_seam_mm=seam('native_gap'),posed_seam_mm=seam('final_gap'),glb_split_difference_mm=metric('merged_glb_error'),bone_pivot_mm=max(a['bones_mm'] for a in f.values()),bone_rotation_component=max(a['bones_rot_error']for a in f.values()),static_seam_mm=max(a['max_mm']for a in build['reopen_seams'].values()),static_reopen=build['reopened'],shots=[k for k,a in f.items()if a.get('image_sha')],frames=list(f))
  if role=='master':
   result[role].update(unaligned_control_mm=metric('control_to_raw_mm'),unaligned_seam_mm=seam('control_seams'))
 assert result['game']['frames']==result['master']['frames']
 write(D/'results.json',result)
 print(json.dumps(result,ensure_ascii=False))
def main():
 p=argparse.ArgumentParser()
 p.add_argument('job',choices=['build','render','verify','all'])
 p.add_argument('keys',nargs='*')
 a=p.parse_args()
 exe=os.environ.get('BLENDER_EXE')or shutil.which('blender')or r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
 if a.job in ('build','all'):
  bridge()
  todo=[]
  for role in ['game','master']:
   f=D/(role+'.blend')
   if not f.exists():todo.append(role);continue
   report=read(D/(role+'-build.json'))
   if report['sha256']!=sha(f)or report['patch_sha256']!=sha(V/'patch.npz'):raise FileExistsError(f)
  if todo:go(exe,'asset.py',['build',*todo])
  go(exe,'audit_locked.py',[])
 if a.job in ('render','all'):
  keys=a.keys or [k for k in read(V/'Browser/camera.json')if(V/'Frames'/(k+'.npz')).is_file()]
  assert keys
  for key in keys:assert key in read(V/'Browser/camera.json')and(V/'Frames'/(key+'.npz')).is_file()
  for role in ['game','master']:go(exe,'shots.py',['full',role,*keys])
 if a.job in ('render','all','verify'):check()
if __name__=='__main__':main()

