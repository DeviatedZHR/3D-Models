"""Bundle the V52.4 comparison page from unmodified Blender WebP frames."""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/"Web"
DEST=ROOT/"Delivery"/"基石少女-V52.4-胸扣与飘带试衣室.html"
COMMON=("front","detail","tilt","0")
EXTRAS=("side","left","35","90","180","-35")
CODES=["H0"]+[f"H{h}T{t}" for h in range(1,4) for t in range(1,4)]
def required():
    for pose in "RA":
        for k in CODES:
            for v in COMMON+(EXTRAS if k=="H0" or k.endswith("T3") else ()):
                yield pose+k+"-"+v, v

def dimensions(raw):
    """Parse WebP header without recompression."""
    if raw[:4]!=b'RIFF' or raw[8:12]!=b'WEBP' or int.from_bytes(raw[4:8],'little')+8!=len(raw):
        raise ValueError("Invalid WebP size or magic bytes")
    kind=raw[12:16]
    if kind==b'VP8X':
        return tuple(int.from_bytes(raw[i:i+3],'little')+1 for i in (24,27))
    if kind==b'VP8L' and raw[20]==47:
        size=int.from_bytes(raw[21:25],'little')
        return (size&16383)+1, ((size>>14)&16383)+1
    if kind==b'VP8 ' and raw[23:26]==b'\x9d\x01\x2a':
        return tuple(int.from_bytes(raw[i:i+2],'little')&16383 for i in (26,28))
    raise ValueError("Unsupported WebP format")

def collect():
    frames, sizes, missing={}, {}, []
    for key,v in required():
        path=ROOT/'Review'/(key+'.webp')
        if not path.is_file():
            missing.append(key)
            continue
        raw=path.read_bytes()
        try:
            wh=dimensions(raw)
        except (ValueError,IndexError) as err:
            raise ValueError(f'{path.name}: {err}') from err
        target=(1000,760) if v=='detail' else (816,1116) if re.fullmatch(r'-?\d+',v) else (864,1080)
        if wh!=target:
            raise ValueError(f'{key} has dimensions {wh}, expected {target}')
        if sizes.setdefault(v,wh)!=wh:
            raise ValueError(f'{key} has dimensions {wh}, expected {sizes[v]} for this view')
        frames[key]='data:image/webp;base64,'+base64.b64encode(raw).decode('ascii')
    if len(frames)+len(missing)!=128:
        raise RuntimeError("Duplicate frame keys or unexpected number of slots")
    print(f'Frames {len(frames)}/128 · missing {len(missing)}', ' '.join(missing[:8]))
    if sizes:
        print('Views', ' '.join(f'{v}={w}×{h}' for v,(w,h) in sizes.items()))
    return frames,missing

def page(frames,extra_code=''):
    template=(WEB/'reader.html').read_text('utf-8')
    # Unaltered source samples. CSS windows restrict the display to the costume.
    for key,sec,zoom,cx,cy in [(8,2.50,2.27,.48,.61),(6,5.48,1.81,.395,1.128),(7,3.23,5.56,.506,.294)]:
        data=base64.b64encode((ROOT/'References'/('ref%d.png'%key)).read_bytes()).decode('ascii')
        token='<article id="ref%d">'%key
        markup=f'<div style="position:relative;overflow:hidden;aspect-ratio:1.43;background:#b2bfd1;margin:0 0 12px;border-radius:4px"><img style="width:{zoom*100}%;max-width:none;position:absolute;left:{50-zoom*cx*100}%;top:{50-1.43*zoom*cy*100}%;" alt="视频 {key} 第 {sec:.2f} 秒" src="data:image/png;base64,{data}"><span style="position:absolute;bottom:5px;right:6px;background:#112340cd;color:white;font-size:12px;padding:1px 6px;border-radius:2px">{sec:.2f} s</span></div>'
        assert token in template
        template=template.replace(token,token+markup)
    code=(WEB/'viewer.js').read_text('utf-8')
    if re.search(r'</script',code+extra_code,re.I):
        raise ValueError("Unexpected script end tag in source")
    data=json.dumps(frames,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
    for token,payload in [('__COUNT__',str(len(frames))),('__CODE__',code+'\n'+extra_code),('__ARCHIVE__',data)]:
        if template.count(token)!=1:
            raise ValueError(f'{token} must occur once')
        template=template.replace(token,payload)
    return template.encode('utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='Report available rendered frames without writing any files.')
    mode.add_argument('--verify',action='store_true',help='Compare the delivered page with the exact current inputs.')
    p.add_argument('--output',type=Path,default=DEST,help='Destination HTML file')
    opt=p.parse_args()
    frames,missing=collect()
    if opt.check:
        return
    if missing:
        raise SystemExit("Incomplete render set. The destination was not changed.")
    raw=page(frames)
    if opt.verify:
        if opt.output.read_bytes()!=raw:
            raise SystemExit("HTML verification failed.")
        print('Verified',opt.output)
    else:
        if opt.output.suffix.lower()!='.html':
            raise SystemExit("Choose an .html destination")
        opt.output.parent.mkdir(exist_ok=True,parents=True)
        opt.output.write_bytes(raw)
        print('Saved',opt.output)
    print(len(raw),'bytes · SHA256',hashlib.sha256(raw).hexdigest())

if __name__=='__main__':
    main()
