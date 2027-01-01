from pathlib import Path
import hashlib,sys,zipfile
root=Path(__file__).resolve().parents[1];p=root/'Work';s=p/'Scratch';mode=sys.argv[1];web=mode=='web'
files=set()
def add(f):
 assert f.is_file() and not f.is_symlink(),f
 files.add(f)
for f in (root/'Site').rglob('*'):
 if f.is_file():add(f)
add(root/'基石少女-V44-启动与API.md')
for x in 'bundle.py release.py play.py'.split():add(p/x)
if not web:
 for f in [*root.glob('*.blend'),*root.glob('*.mp4'),root/'归档索引.md',root/'基石少女-V44-同帧对照.png']:add(f)
 for x in 'labtt.html minitt.html fulltt.html turntt.html views43.json views44.json views44.py fullcheck.py turncheck.py edge.ps1 movie.js orbit.js slow.js compare.js capture.py visible.js plate.js export_turn.py turn.py skin.mjs checkContact.mjs checkContact.py pack_contact.py gate.js hook.js ui-check.js inject.py httpcheck.py runui.ps1 perf.js perf.py metrics.py verifyfilms.py video.py build_report.py review44.html preview44.html check_zip_blend.py package44.py validate44.py'.split():add(p/x)
 for f in (root/'Input').glob('*'):
  if f.is_file():add(f)
 for f in (root/'Review').glob('*'):
  if f.suffix in ['.html','.json','.png']and f.name not in ['Test.json','ziphttp.json']:add(f)
 for d in ['Review/Master','Review/B','Review/C','Review/HD','Review/OFF','Bind/Game','Bind/QA']:
  for f in (root/d).glob('*.png'):add(f)
 for f in (root/'Bind').glob('*'):
  if f.suffix in ['.json','.npy','.npz','.py','.md'] and f.stem not in ['web','web_candidate','pregame','premaster','trial','prelim','probe','testray','testcollar','testextend','scarf_test']:add(f)
 for f in (root/'Drape').glob('*'):
  if f.is_file() and (f.suffix in ['.md','.json','.png','.py'] or f.name in ['final.npz','ref_hits.csv','final_hits.csv']):add(f)
 for x in ['master.py','Master_receipt.json']:add(root/'Viz'/x)
 assert len(list((root/'Review/Master').glob('*.png')))==117
name='ThreeJS工程' if web else '独立归档'
dst=root/f'基石少女-V44-{name}.zip'
def filehash(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
 lines=[]
 for f in sorted(files):
  n=f.relative_to(root).as_posix()
  lines.append(filehash(f)+'  '+n)
  z.write(f,'V44/'+n,compress_type=zipfile.ZIP_STORED if f.suffix in ('.png','.mp4','.webp','.gz')else zipfile.ZIP_DEFLATED)
 z.writestr('V44/SHA256SUMS.txt','\n'.join(lines)+'\n')
print(dst,len(files),dst.stat().st_size,flush=True)
folder=s/('SiteZip' if web else 'FinalZip')
with zipfile.ZipFile(dst) as z:
 assert all(n.startswith('V44/')and '..'not in n for n in z.namelist())
 z.extractall(folder)
tree=folder/'V44'
for line in (tree/'SHA256SUMS.txt').read_text('utf8').splitlines():
 h,n=line.split('  ',1);assert filehash(tree/n)==h,n
print('Extracted, all checksums match.')
