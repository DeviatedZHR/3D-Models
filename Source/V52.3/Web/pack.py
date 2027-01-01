from pathlib import Path
import json,base64,hashlib,sys
D=Path(__file__).resolve().parents[1]
T=D/'Temp'; W=D/'Web'
read=lambda f:(W/f).read_text('utf8')
shots={};missing=[]
def add(p,k,v):
 name=p+k+'-'+v
 fp=D/'Review'/(name+'.webp')
 if p=='A' and k in ['F2','CF','DF']:
  fp=D.parent/'V52.2'/'Review'/('F2-'+dict(F2='coat',CF='gray',DF='dress')[k]+'-'+v+'.webp')
 if not fp.is_file():
  missing.append(name);return
 d=fp.read_bytes()
 assert d[:4]==b'RIFF'and d[8:12]==b'WEBP' and int.from_bytes(d[4:8],'little')+8==len(d),name
 shots[name]='data:image/webp;base64,'+base64.b64encode(d).decode()
for p in 'AR':
 for k in ['F2','G0','G1','G2','G3']:
  for v in '0 35 90 135 180 -135 -90 -35 front high side back'.split():add(p,k,v)
 for k in ('CF','C0','DF','D0'):
  for v in '0 35 90 180 front side high back'.split():add(p,k,v)
 for k in ['B90','B85','M']:
  for v in ['high','front']:add(p,k,v)
 for k in ['G2','B90','B85']:add(p,k,'clasp')
 for k in ['G2','M']:add(p,k,'lapel')
print('Review',len(shots),'missing',len(missing),' '.join(missing[:12]))
assert len(shots)+len(missing)==206
draft='--preview' in sys.argv
if not draft:assert not missing
script=read('viewer.js')+'\n'+read('plots.js')+'\n'
def webpage(run):
 return read('reader.html').replace('__COUNT__',str(len(shots))).replace('__SECTIONS__',(D/'Audit/sections.json').read_text('utf8')).replace('__CODE__',script+run).replace('__ARCHIVE__',json.dumps(shots,separators=(',',':'))).encode('utf8')
if not draft:
 result=webpage('render()')
 out=D/'Delivery/基石少女-V52.3-双姿态试衣室.html'
 if '--verify' in sys.argv:assert out.read_bytes()==result
 else:out.write_bytes(result)
 print('HTML',len(result))
if '--qa' in sys.argv or draft:
 labels=['pc','mobile','sections','collars','layers','compare','duo','details','material','pose','quiz']
 if draft:labels=sys.argv[sys.argv.index('--preview')+1:]
 for mode in labels:
  run="const job='"+mode+"';\n"+read('proof.js')
  (T/(mode+'.html')).write_bytes(webpage(run))
 (T/'phone.html').write_text('<body style="margin:0;background:#dce2ea"><iframe style="border:none;width:390px;height:1150px" src="mobile.html"></iframe></body>','utf8')
