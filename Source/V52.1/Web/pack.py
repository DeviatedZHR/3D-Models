"""Build a standalone V52.1 review in a full project workspace. The --demo path never writes into Delivery."""
import argparse,base64,hashlib,json,re,struct
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent;D=W.parent;R=D/'Review';Old=D.parent/'V52';T=D/'Temp/Web'
final=D/'Delivery/基石少女-V52.1-八向试衣与肩宽对照.html'
angles=(0,35,90,135,180,-135,-90,-35)
models=('S1','S2','S3','white','side','coat','E2','V52','ref')
def width():
    h=1340.573213824
    with np.load(D.parent/'V51.1/Temp/tri.npz')as z:
        tri={k:z[k]for k in ['0938','0939']}
    vals={}
    for k,path in [('V52',Old/'Fit/fit-V52.npz')]+[(s,D/'Shoulder'/(s+'.npz'))for s in ('S1','S2','S3')]:
        with np.load(path)as z:
            xs=[]
            for tag,f in tri.items():
                p=z['Game_'+tag].astype(float)*1000.
                a,b=p[f].reshape(-1,3),p[f[:,[1,2,0]]].reshape(-1,3)
                keep=(a[:,2]>h)!=(b[:,2]>h)
                s=a[keep];d=b[keep]-s
                xs.append(s[:,0]+d[:,0]*(h-s[:,2])/d[:,2])
        vals[k]=round(float(xs[0].max()-xs[1].min()),5)
    assert vals['V52']>vals['S1']>vals['S2']>vals['S3']>320 and abs(vals['V52']-395.8464)<.1,vals
    vals.update(M=361.4,X=365.0)
    return vals
def source(k,a,demo):
    if k in ('E2','V52','ref'):return Old/'Review'/f'{k}-{a}.webp'
    if not demo:return R/f'{k}-{a}.webp'
    if k in ['white','coat','side']:
        n=['white','side','coat'].index(k)
        return Old/'Review'/f'step{n}-{a if a in (0,35,180)else 35}.webp'
    return Old/'Review'/f'{"E2" if k=="S1" else "V52"}-{a}.webp'
def wh(b):
    assert b[:4]==b'RIFF' and b[8:12]==b'WEBP' and len(b)==int.from_bytes(b[4:8],'little')+8
    t=b[12:16];data=b[20:]
    if t==b'VP8X':return tuple(1+int.from_bytes(data[i:i+3],'little')for i in (4,7))
    if t==b'VP8 ' and data[3:6]==b'\x9d\x01\x2a':return tuple(w&0x3fff for w in struct.unpack('<HH',data[6:10]))
    if t==b'VP8L' and data[0]==47:
        v=int.from_bytes(data[1:5],'little');return 1+(v&0x3fff),1+((v>>14)&0x3fff)
    raise ValueError('Unexpected WEBP layout')
def plates(demo):
    packed={};seen={}
    missing=[str(source(k,a,demo))for k in models for a in angles if not source(k,a,demo).is_file()]
    if missing:raise FileNotFoundError('Missing renders: '+', '.join(missing))
    for k in models:
        for a in angles:
            key=f'{k}-{a}';raw=source(k,a,demo).read_bytes()
            assert wh(raw)==(1632 if k=='ref'else 816,1116),(key,wh(raw))
            digest=hashlib.sha256(raw).hexdigest()
            if not demo and digest in seen:raise ValueError('Duplicate source '+key+' and '+seen[digest])
            seen[digest]=key
            packed[key]='data:image/webp;base64,'+base64.b64encode(raw).decode('ascii')
    return packed
def build(demo,check):
    imgs=plates(demo);numbers=width();print('Widths mm',numbers)
    body=(W/'viewer.html').read_text('utf8');js=(W/'viewer.js').read_text('utf8')
    assert body.count('/*__JS__*/')==js.count('/*__PLATES__*/')==js.count('/*__WIDTHS__*/')==1
    if demo:body=body.replace('基石少女 · 八向试衣','临时占位 · 勿交付')
    text=body.replace('/*__JS__*/',js.replace('/*__WIDTHS__*/',json.dumps(numbers)).replace('/*__PLATES__*/',json.dumps(imgs,separators=(',',':'))))
    assert '/*__' not in text and text.count('data:image/')==72 and 'https://' not in text
    path=T/'demo.html' if demo else final
    path.parent.mkdir(exist_ok=True,parents=True)
    if check or not demo and path.exists():
        if text!=path.read_text('utf8'):raise ValueError('Existing file differs from current sources. Check the renders and the requested output path.')
    else:path.write_bytes(text.encode('utf8'))
    report=path.read_text('utf8')
    assert report==text
    marker='const archive='
    archive=json.JSONDecoder().raw_decode(report,report.index(marker)+len(marker))[0]
    assert len(archive)==72 and archive==imgs
    print('PASS 72 plates / exact source bytes',path, path.stat().st_size,'bytes')
    return text
def qa(text,screens):
    T.mkdir(exist_ok=True,parents=True)
    tests=dict(test=(W/'qa.js').read_text('utf8'))
    if screens:
        tests.update(desktop="render()",collar="$('edge').checked=true;$('line').checked=true;setZoom('top');",refs="setMode('refs');setZoom('head')",dress="setMode('dress')",layers="ang=35;setMode('stack')",slider="setMode('wipe');setZoom('top');setAxis('y');move(40)",phone_inner="setMode('refs');setZoom('head')",phone_wipe_inner="setMode('wipe');setZoom('core')",phone_dress_inner="setMode('dress')")
    for key,js in tests.items():
        temp=text.replace("/*START*/render();",js)
        assert temp!=text
        (T/(key+'.html')).write_bytes(temp.encode('utf8'))
        if key.endswith('_inner'):
            link='<!doctype html><body style="margin:0"><iframe style="border:0" width="390" height="1000" src="'+key+'.html"></iframe></body>'
            (T/(key[:-6]+'.html')).write_bytes(link.encode('utf8'))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--demo',action='store_true',help='Use layout fixtures under Temp/Web for development only')
    ap.add_argument('--check',action='store_true',help='Confirm exact byte match of the current build and renders')
    ap.add_argument('--qa',action='store_true',help='Stage interactive checks in Temp/Web')
    ap.add_argument('--screens',action='store_true',help='Stage extra desktop and mobile preview pages')
    opt=ap.parse_args()
    text=build(opt.demo,opt.check)
    if opt.qa:qa(text,opt.screens)

