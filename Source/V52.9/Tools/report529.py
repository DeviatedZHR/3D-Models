"""Bundle inspected stills and evaluated data in one offline viewer. No external URLs."""
from pathlib import Path
import base64,sys,json,math,hashlib
T=Path(__file__).resolve().parent;D=T.parent;A=D/'Audit';R=D/'Review'
def read(f):return json.loads((A/f).read_bytes())
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)
draft='--check-layout'in sys.argv
metrics=read('metrics.json');m=read('sections.json');audit={};links={};skel={}
r=read('ref529.json');bones=read('bones.json')
for k in ['C','E1','E2','E3']:
 tag='C3+D3' if k=='C'else k;d=read(tag+'.json')
 assert len(d)==110 and (k=='C'or all(not any(z[q]for q in ('hits','metal','panels'))for z in d.values()))
 links[k]={f:[t['links'][s]for s in ['0958-0937','0000-0938','0954-0939']]for f,t in d.items()}
 skel[k]={i+1:[[[round(v,2)for v in pt]for pt in chain] for chain in t]for i,t in enumerate(bones[tag][:-1])}
 audit[k]=[sum(any(j in z['hits'] for j in p)for z in d.values())if p else sum(bool(z['metal'])for z in d.values()) for p in [['0972-0937'],['0958-0937','0958-0940','0954-0939','0000-0938'],None,['0538-0938','0538-0939','0538-0954','0538-0958','0538-0000']]]
for k in ['D','X']:
 skel[k]={}
 for f,t in r['models'][k]['frames'].items():
  skel[k][f]=[[t[u]for u in chain]for chain in [['spine','ribs','chest','neck','head'],*[[v+s for v in ['clavicle','shoulder','elbow','wrist','finger']]for s in 'RL'],*[[v+s for v in ['hip','knee','ankle','toes']]for s in 'RL']]]
for k,v in m.items():
 for f,g in v.items():
  for pl,t in g.items():
   for n in ['base','pin','crown']:t.pop(n,None)
   for n,rows in t.items():
    t[n]=[[int(round(v*100))for v in row]for row in rows if max(abs(i) for i in row)<3000]
media={}
def store(p):
 assert p.stat().st_size>600,p
 media[p.stem]='data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
for p in [*R.glob('*.webp'),*(R/'Motion').glob('*.webp'),*(D/'Temp/ref').glob('*.webp')]:store(p)
store(D/'References/ref6.png');media['ref']=media.pop('ref6')
for i,s in enumerate((D/'References/video6.b64').read_text().splitlines()):media['v'+str(i)]='data:image/png;base64,'+s
def need(n,fallback):
 if n not in media:
  assert draft,n
  media[n]=media.get(fallback,media['v1'])
for k in ['C','E1','E2','E3']:
 for n in ['chest','near','r45','l45','side2','tilt','match','rear','frontfull','oblique','profile','back','macro','white','white45','whitefront','cloth','cloth45']:
  need(k+'-001-'+n,'C-001-'+n)
 for f in [0,1,13,25,37,85]:
  for v in ['arms','armfront','oblique']+(['right']if f else []):need(k+'-%03d-'%f+v,'C-%03d-'%f+v)
 for i in range(1,110):
  a=74-i if 37<i<=73 else i
  if k=='C':
   need(f'C-{a:03d}-frontfull-m','v1')
   b=75 if a==74 else a if a%2 else a-1
   need(f'C-{b:03d}-arms-m','v1')
  else:
   need(f'{k}-frontfull-{i:03d}',f'C-{a:03d}-frontfull-m')
   if k=='E2':need(f'E2-arms-{i:03d}','v1')
for k in 'DX':
 for f in range(1,110,3):need(f'{k}-{f:03d}-f','v1')
 for f in (1,13,25,37,85):need(f'{k}-{f:03d}-s','v1')
source=(T/'review.html').read_text('utf8')
red=read('redline.json')
data=dict(cuts=m,check=audit,metrics=metrics,links=links,skel=skel,red=red)
out=source.replace('__TABLE__',(A/'ref_table.html').read_text('utf8')).replace('__DATA__',js(data)).replace('__MEDIA__',js(media)).replace('__SCRIPT__',(T/'review.js').read_text('utf8'))
dest=D/('Temp/reviewCheck.html'if draft else 'Delivery/基石少女-V52.9-试衣与动作审阅.html')
dest.write_text(out,'utf8')
print(dest,len(out),len(media),audit)
