from pathlib import Path
import json,base64,hashlib,sys
D=Path(__file__).resolve().parents[1]
temp=D/'Temp'
files={}
angles=['0','35','90','135','180','-135','-90','-35']
details=['front','high','side','back']
srcdir=D/'Review'
for k in ('S2','F1','F2','F3'):
 for layer in ['gray','dress','coat']:
  if k=='F1' and layer=='gray':continue
  for a in angles+details:
   key=k+'-'+layer+'-'+a
   f=srcdir/(key+'.webp')
   if not f.is_file() and k=='S2' and a in angles and layer!='gray':
    f=D.parent/'V52.1/Review'/(('S2'if layer=='coat' else 'white')+'-'+a+'.webp')
   data=f.read_bytes()
   assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
   files[key]='data:image/webp;base64,'+base64.b64encode(data).decode()
assert len(files)==132
html=(D/'Web/reader.html').read_text('utf8').replace('__ARCHIVE__',json.dumps(files,separators=(',',':'))).replace('__METRICS__',(D/'Audit/sections.json').read_text('utf8')).replace('__JS__',(D/'Web/viewer.js').read_text('utf8'))
assert html.count('data:image/webp;base64,')==132
out=D/'Delivery/基石少女-V52.2-四版试衣与剖面对照.html'
if '--check' in sys.argv:assert out.read_bytes()==html.encode('utf8')
else:out.write_bytes(html.encode('utf8'))
print('packed',len(files),out.stat().st_size)
if '--qa' in sys.argv:
 for mode in ['test','overview','form','dress','coat','cut','desktop','phone']:
  code=(D/'Web/sheets.js').read_text('utf8')
  page=html.replace('/*START*/render()','const job='+json.dumps(mode)+';\n'+code)
  assert page!=html
  (temp/(mode+'.html')).write_bytes(page.encode('utf8'))

