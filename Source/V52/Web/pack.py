"""V52 offline review. Uses Python's standard library only; never modifies source plates."""
import argparse,base64,hashlib,json,re,struct
from pathlib import Path
W=Path(__file__).resolve().parent
D=W.parent
R=D/'Review'
T=D/'Temp/Page'
final=D/'Delivery/基石少女-V52-八向服装对照.html'
angles=(0,35,90,135,180,-135,-90,-35)
zooms=(0,35,-35,180)
layers=(0,35,180)
def expected():
    for a in angles:
        for k in ('E2','V52','ref','clay'):
            yield f'{k}-{a}', (1632 if k in ('ref','clay') else 816, 1116)
    for a in zooms:
        for k in ('E2','V52'):
            yield f'{k}-z{a}',(960,1120)
    for a in layers:
        yield f'layers-{a}',(3264,1116)
def size(raw):
    if raw[:8]==b'\x89PNG\r\n\x1a\n':return struct.unpack('>II',raw[16:24])
    if raw[:4]!=b'RIFF' or raw[8:12]!=b'WEBP' or len(raw)!=int.from_bytes(raw[4:8],'little')+8:
        raise ValueError('Invalid or incomplete WEBP')
    t=raw[12:16];b=raw[20:]
    if t==b'VP8X':return tuple(1+int.from_bytes(b[i:i+3],'little')for i in (4,7))
    if t==b'VP8 ' and b[3:6]==b'\x9d\x01\x2a':return tuple(w&0x3fff for w in struct.unpack('<HH',b[6:10]))
    if t==b'VP8L' and b[0]==47:
        v=int.from_bytes(b[1:5],'little');return 1+(v&0x3fff),1+((v>>14)&0x3fff)
    raise ValueError('Unsupported WEBP layout')
def fixture(key):
    if key.startswith(('ref','clay')):return R/'ref-0.webp'
    if key.startswith('layers'):return D.parent/'V51.2/Review/coat-0.webp'
    if '-z' in key:return D/'Temp/E2-z35.png'
    return D/'Temp/E2-0.png'
def load(dry):
    missing=[k for k,w in expected()if not (R/(k+'.webp')).is_file()]
    if missing and not dry:raise FileNotFoundError('Missing source plates: '+', '.join(missing))
    data={};sign={}
    for k,w in expected():
        p=R/(k+'.webp')
        if dry and not p.is_file():p=fixture(k)
        b=p.read_bytes();actual=size(b)
        if actual!=w:raise ValueError(f'{p.name} dimensions {actual}, expected {w}')
        ext='png' if b.startswith(b'\x89PNG')else 'webp'
        if not dry and ext!='webp':raise ValueError('Not WEBP: '+p.name)
        h=hashlib.sha256(b).hexdigest()
        if not dry and h in sign:raise ValueError('Unexpected duplicate plates '+k+' and '+sign[h])
        sign[h]=k
        data[k]='data:image/'+ext+';base64,'+base64.b64encode(b).decode('ascii')
    return data
def build(dry=False):
    data=load(dry)
    body=(W/'viewer.html').read_text('utf8')
    src=(W/'viewer.js').read_text('utf8')
    assert body.count('/*__JS__*/')==1 and src.count('/*__PLATES__*/')==1
    if dry:body=body.replace('静态选型','临时占位 · 勿交付').replace('服装重建','临时占位')
    text=body.replace('/*__JS__*/',src.replace('/*__PLATES__*/',json.dumps(data,separators=(',',':'))))
    check(text,data)
    out=T/'demo.html' if dry else final
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.is_file() and not dry:
        current=out.read_text('utf8')
        if current!=text:raise FileExistsError('Refusing to replace an existing different deliverable. Rename the file before a new build.')
    else:out.write_bytes(text.encode('utf8'))
    assert out.read_text('utf8')==text
    print('Built',out,len(data),'plates',out.stat().st_size,'bytes')
    return text
def check(text,data):
    token='const archive='
    i=text.index(token)+len(token)
    packed=json.JSONDecoder().raw_decode(text,i)[0]
    assert len(packed)==43 and packed==data
    assert text.count('data:image/')==43 and "/*__" not in text
    assert not re.search(r'''(?:src|href)\s*=\s*["'](?:https?:|//|file:)''',text)
    assert all(key in text for key in ['E2','V52','女管理员','小刻','内搭与内裙','滑动对照'])
    print('PASS 43 embedded plates / exact source bytes')
def qa(text,screens):
    T.mkdir(exist_ok=True,parents=True)
    for k,js in [
     ('desktop','render();'),
     ('clay',"$('edge').checked=true;$('waist').checked=true;setMode('clay');setAngle(35);focus('bodice');"),
     ('detail',"setMode('pair');setAngle(35);focus('bodice');"),
     ('layers',"setMode('stack');setAngle(180);"),
     ('slider',"setMode('wipe');setAngle(-35);focus('bodice');move(45);"),
     ('test',(W/'qa.js').read_text('utf8')),
     ('phone_inner',"setMode('four');"),
     ('phone_wipe_inner',"setMode('wipe');focus('waist');")]:
        if not screens and k!="test":continue
        tmp=text.replace('/*START*/render();',js)
        assert tmp!=text
        (T/(k+'.html')).write_text(tmp,'utf8')
    if not screens:return
    for k in ['phone','phone_wipe']:
        (T/(k+'.html')).write_text('<!doctype html><body style="margin:0"><iframe style="border:0" width="390" height="1050" src="'+k+'_inner.html"></iframe></body>','utf8')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--demo',action='store_true',help='Preview layout using stand-ins for missing files in Temp/Page only')
    parser.add_argument('--check',action='store_true',help='Read-only check of an existing deliverable against all 43 source images')
    parser.add_argument('--qa',action='store_true',help='Stage offline WebView self-test pages in Temp/Page')
    parser.add_argument('--screens',action='store_true',help='Stage temporary responsive layout tests')
    a=parser.parse_args()
    if a.check:
        text=(T/'demo.html' if a.demo else final).read_text('utf8')
        check(text,load(a.demo))
    else:text=build(a.demo)
    if a.qa:qa(text,a.screens)

