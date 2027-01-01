"""V53.3 contact sheet. Generate the offline print page; board533.ps1 renders it in Edge.
Use -Test on the PowerShell entry point only with isolated fixtures in Temp/trmB.
"""
from pathlib import Path
import argparse,base64,json,math,sys
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parents[1]
TEMP=ROOT/'Temp'
OUT='基石少女-V53.3-袖线与举臂对比.png'
NAMES={'S0':'V53.2 · R1 对照','S1':'V53.3 · 肩线与全身精修','D':'女管理员','X':'小刻'}
W,H=2240,1660
def read_image(p):
    raw=p.read_bytes()
    im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_UNCHANGED)
    if im is None or im.shape[:2]!=(760,920) or np.ptp(im[:,:,:3])<50:raise ValueError(p)
    if im.shape[-1]==4 and im[:,:,3].max()<250:raise ValueError(p)
    return 'data:image/webp;base64,'+base64.b64encode(raw).decode('ascii')

def figure(src,hot):
    # The SVG uses the original camera's 920 x 760 pixel space.
    box=''
    if hot:
        ppm=760./630.
        x=460.-160.*ppm;y=380.-(1320.-1250.)*ppm
        coord=f'x="{x:.6f}" y="{y:.6f}" width="{320*ppm:.6f}" height="{230*ppm:.6f}"'
        box=(f'<rect {coord} fill="none" stroke="#fff" stroke-width="7.5" opacity=".88"/>'
             f'<rect {coord} fill="none" stroke="#b92b42" stroke-width="4.3"/>')
    return ('<svg viewBox="0 0 920 760" class="render">'
            f'<image width="920" height="760" href="{src}"/>{box}</svg>')

def plot(vals,ylim):
    xx=lambda i:65.+(i-1)*430./72
    yy=lambda v:80.-68.*v/ylim
    guide='<path d="M65 12H495M65 46H495M65 80H495" stroke="#d5e1ea" fill="none"/>'
    label=f'<text x="55" y="19" text-anchor="end">{ylim}%</text><text x="55" y="85" text-anchor="end">0</text>'
    pts=' '.join(f'{xx(j):.2f},{yy(v):.2f}'for j,v in enumerate(vals,1))
    for j,a in [(1,'start'),(37,'middle'),(73,'end')]:
        label+=f'<text x="{xx(j)}" y="106" text-anchor="{a}">F{j:03}</text>'
    return ('<svg viewBox="0 0 520 118" class="chart">'+guide+
            '<path d="M280 9V82" stroke="#acbdcb" stroke-dasharray="4 4" stroke-width="1.7"/>'+
            f'<polygon points="65,80 {pts} 495,80" fill="currentColor" opacity=".10"/>'+
            f'<polyline points="{pts}" stroke="currentColor" fill="none" stroke-width="3.7" stroke-linejoin="round"/>'+
            f'<circle cx="280" cy="{yy(vals[36]):.2f}" r="5.8" fill="currentColor" stroke="white" stroke-width="1.6"/>'+label+'</svg>')

def build(test):
    path=TEMP/'trmB' if test else ROOT
    a=json.loads((path/'Audit/area533.json').read_bytes())
    reg=a['region']
    if a['pixels']!=73600 or reg['x']!=[-160,160] or reg['z']!=[1090,1320] or reg['frames']!=[1,73] or reg['pitch_mm']!=1:
        raise RuntimeError('Measurement window differs from the overlay.')
    models=a['models'];series={}
    for k in NAMES:
        data=models[k];frames=data['frames']
        if len(frames)!=73:raise ValueError(k)
        vals=[]
        for i in range(1,74):
            row=frames[str(i)]
            assert 0<=row['largest']<=row['yellow']<=row['cloth']<=73600
            assert abs(row['boxPct']-100.*row['yellow']/73600)<.00051
            vals.append(row['boxPct'])
        assert abs(data['mean']['boxPct']-sum(vals)/73)<.00051
        series[k]=vals
    ymax=max(5,5*math.ceil(max(map(max,series.values()))/5))
    upper=[];lower=[]
    for k,name in NAMES.items():
        data=models[k];p=data['frames']['37']
        base=path/'Review/Study'
        gray=figure(read_image(base/(k+'-detail0.webp')),False)
        hot=figure(read_image(base/(k+'-hot37.webp')),True)
        header=f'<header><em>{k}</em>{name}</header>'
        upper.append(f'<article class="{k}">{header}{gray}</article>')
        rows=(f'<div class="peak">F037 拉伸占比<b>{p["boxPct"]:.3f}%</b></div>'
              f'<div>F001–073 平均占比<b>{data["mean"]["boxPct"]:.3f}%</b></div>'
              f'<div>F037 最大连片<b>{p["largest"]:,} mm²</b></div>')
        lower.append(f'<article class="{k}">{hot}<section>{rows}</section>{plot(series[k],ymax)}</article>')
        print(k,f'F037 {p["boxPct"]:.3f}%, mean {data["mean"]["boxPct"]:.3f}%, largest {p["largest"]}')
    template=(ROOT/'Tools/board533.html').read_text('utf8')
    doc=template.replace('__UPPER__',''.join(upper)).replace('__LOWER__',''.join(lower))
    doc=doc.replace('__STAMP__','测试样张　·　仅供排版复核' if test else '基石少女　 /　 服装与动作对比')
    assert doc.count('data:image/webp;')==8 and '__UPPER__'not in doc
    output=TEMP/('trmBoardSample.html'if test else 'board533.html')
    output.write_text(doc,'utf8')
    print(output)

def publish(shot,test):
    p=Path(shot).resolve()
    if p.parent!=TEMP or not p.name.startswith('trmBoard_'):raise ValueError(p)
    data=p.read_bytes();im=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
    if im is None or im.shape[:2]!=(H,W):raise ValueError('Unexpected screenshot dimensions')
    for x in (48,588,1128,1668):
        for y in (275,790):
            # Require foreground in all eight panels. This check is independent of colors/thresholds.
            cut=im[y:y+365,x+60:x+460]
            if np.std(cut)<9:raise RuntimeError(f'Blank image at {x},{y}')
    destination=(TEMP/'trmBoardSample.png' if test else ROOT/'Delivery'/OUT)
    destination.parent.mkdir(exist_ok=True)
    if destination.is_file():
        if destination.read_bytes()==data:
            print('Verified existing identical file',destination)
            return
        for attr in ('user.library-file-id','user.library-file-version'):
            if Path(str(destination)+':'+attr).exists():
                raise RuntimeError('The previous board has a saved identity. Use a new filename.')
    destination.write_bytes(data)
    assert destination.read_bytes()==data
    print(destination,len(data),'bytes')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--publish')
    args=ap.parse_args()
    if args.publish:publish(args.publish,args.test)
    else:build(args.test)

