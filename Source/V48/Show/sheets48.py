"""Render tiled HTML inspection sheets from the immutable full-material camera frames."""
from pathlib import Path
import subprocess,html,json,sys
p=Path(__file__).resolve().parent
scratch=p/'Scratch'
def make(name,files,cols,w):
 h=int(w*1050/1600)
 items=list(files)
 doc=f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#081a31;display:grid;grid-template-columns:repeat({cols},{w}px)}}img{{width:{w}px;height:{h}px}}</style>'
 for f in items:
  assert f.is_file(),f
  doc+='<img src="'+html.escape(f.resolve().as_uri())+'">'
 file=scratch/(name+'.html');file.write_text(doc,'utf8')
 W=w*cols;H=h*((len(items)+cols-1)//cols)
 subprocess.run(['pwsh','-NoProfile','-File',str(p/'edge.ps1'),'-page',str(file),'-job',name,'-shot',str(scratch/(name+'.png')),'-flags',f'--window-size={W},{H} --allow-file-access-from-files'],check=True)
if 'static'in sys.argv:
 make('SteadyChecks',[p/'Stable'/f'frame{i:04}.jpg'for i in range(0,18,2)],3,500)
 files=sorted((p/'Previews').glob('*.jpg'))
 for i in range(0,len(files),10):make('Material'+str(i),files[i:i+10],2,590)
 make('LowerChecks',[scratch/'Low48'/f'frame{i-1:04}.jpg'for i in [16,48,64,87,88,89,90,106,107,117,124,125]],3,500)
if 'all'in sys.argv:
 for src in ['Audit48','Legacy48']:
  groups={}
  for index,rec in enumerate(json.loads((p/(src+'.json')).read_bytes())['frames']):
   groups.setdefault(rec['id'],[]).append((max(x[0]for view in rec['views']for x in view),index))
  files=[]
  for key,g in groups.items():
   for idx in [max(g)[1],g[len(g)//2][1]]:
    files.append(scratch/src/f'frame{idx:04}.jpg')
  for i in range(0,len(files),8):make('Review'+src+str(i),files[i:i+8],2,590)

