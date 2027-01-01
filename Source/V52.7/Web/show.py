"""Static, source-byte-preserving offline viewer. --fixture is for local QA only."""
from pathlib import Path
import argparse, base64, hashlib, json, re, struct, xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('--fixture',action='store_true')
ap.add_argument('--verify',action='store_true')
ap.add_argument('--pick',choices=['Q1','Q2','Q3'],default='Q2')
ap.add_argument('--form',choices=['R1','R2','R3'],default='R2')
args = ap.parse_args()
base = root.parent/'V52.6' if args.fixture else root
codes = 'H0 H21 K3 P2 Q1 Q2 Q3 R1 R2 R3'.split()
proxy = dict(zip(codes,'H0 H21 K3 P2 P1 P2 P3 K1 K2 K3'.split())) if args.fixture else {c:c for c in codes}
index, sizes, assets, hashes, images = {}, {}, [], {}, {}
def add(name, path):
    data = path.read_bytes()
    mime = path.suffix[1:].lower()
    if mime=='png':
        assert data.startswith(b'\x89PNG\r\n\x1a\n') and len(data)>4096, path
        size = struct.unpack_from('>II',data,16)
    elif mime=='svg':
        elem = ET.fromstring(data)
        if 'viewBox' in elem.attrib:
            size = tuple(round(float(v)) for v in re.split(r'[, ]+',elem.attrib['viewBox'])[2:])
        else:
            size = tuple(int(elem.attrib[k].replace('px','')) for k in ('width','height'))
        mime='svg+xml'
    else:
        assert mime=='webp' and data[:4]==b'RIFF' and data[8:12]==b'WEBP',path
        assert len(data)==int.from_bytes(data[4:8],'little')+8 and len(data)>3000,path
        if data[12:16]==b'VP8X':
            size = tuple(1+int.from_bytes(data[j:j+3],'little') for j in (24,27))
        elif data[12:16]==b'VP8L':
            bit = int.from_bytes(data[21:25],'little')
            size = 1+(bit&16383),1+((bit>>14)&16383)
        else:
            assert data[12:16]==b'VP8 ', path
            size = tuple(v&16383 for v in struct.unpack_from('<HH',data,26))
    assert len(size)==2 and min(size)>200 and name not in index,(name,path,size)
    sha=hashlib.sha256(data).digest()
    if sha not in hashes:
        hashes[sha]=len(assets)
        assets.append([mime,base64.b64encode(data).decode('ascii')])
    index[name]=hashes[sha]
    sizes[name]=size

cams = {'R':'front detail l45 r45 l90 r90 tilt match 0 35 90'.split(),'A':['front','0','35'],'U':['front','0','35'],'B':['front','0','35']}
for v in ['side','-35','180','macro','crown']:
    if all((base/'Review'/f'R{proxy[c]}-{v}.webp').is_file() for c in codes):
        cams['R'].append(v)
for pose, angles in cams.items():
    images[pose]=[]
    for c in codes:
        standin='U' if args.fixture and pose=='B' else pose
        paths={a:base/'Review'/f'{standin}{proxy[c]}-{a}.webp' for a in angles}
        if pose=='B' and (args.fixture and c in codes[:3] or not any(p.exists() for p in paths.values())):
            continue
        for a,p in paths.items():add(pose+c+'-'+a,p)
        images[pose].append(c)
    for a in angles:
        assert len({sizes[pose+c+'-'+a] for c in images[pose]})<=1,(pose,a)
if not images['B']:
    del images['B'],cams['B']
count=len(index)
for k,desc in [('fit','贴合'),('shape','造型')]:
    t = ('V52.6-'+('尺寸' if k=='fit' else '贴合')) if args.fixture else 'V52.7-'+desc
    test_png = root/'Temp'/('slice-'+('fit' if k=='fit' else 'style')+'-test.png')
    add(k,test_png if args.fixture and test_png.is_file() else base/'Delivery'/('基石少女-'+t+'剖面.png'))
add('ref',base/'References/ref6.png')
assert sizes['ref']==(1280,1707) and sizes['RP2-match']==(1440,1140)
for d in ['Audit','Temp']:
    p=root/d/'alloy-uv.svg'
    if p.is_file():
        add('uv',p)
        break
swatch=root/'Audit/alloy-p2.webp'
proof={}
if swatch.is_file():
    mat=json.loads(swatch.with_suffix('.json').read_bytes())
    assert mat['source']==json.loads((root/'Audit/build.json').read_bytes())['sha256']
    assert mat['image']==hashlib.sha256(swatch.read_bytes()).hexdigest()
    add('swatch',swatch)
    assert sizes['swatch']==sizes['RP2-detail']
    proof={k:mat['material'][k] for k in ['arch_faces','arch_uv_equal','remapped_faces','triangle_count','new_uv_min_triangle_area']}
crop=[38,947,960,760]
stats, contours = {},{}
info=base/'Audit/projection.json'
if info.is_file():
    data=json.loads(info.read_bytes())
    if data.get('crop',crop)==crop:
        for c in codes:
            key='R'+proxy[c]
            row=data.get('stats',{}).get(key,{})
            if 'ratio' in row and 'white_field_px' in row:
                stats[c]={k:round(float(row[k]),3) for k in ['ratio','white_field_px','areaVsH0','width'] if k in row}
            contour=data.get('paths',{}).get(key,'')
            if re.fullmatch(r'[MmLlHhVvCcSsQqTtAaZz0-9\.eE\s\,\-\+]+',contour):
                contours[c]=contour
gaps={}
sec=root/('Temp/slice-readings.json' if args.fixture else 'Audit/sections.json')
if sec.is_file():
    info=json.loads(sec.read_bytes())
    if not args.fixture:
        assert info['chosen']==args.pick, 'Section figures do not match the selected Q model'
        build=root/'Audit/build.json'
        if build.exists():assert info['sha256']==json.loads(build.read_bytes())['sha256'],'Section/source mismatch'
    for c,row in info['cases'].items():
        n,sp=row['nearest'],row['samples']
        gaps[c]=[row['top']['crown_inner'],sp['middle']['seat_inner'],sp['loop']['base_inner'],
                 n['tip']['inner']['mm'],n['base']['inner']['mm'],n['ring']['inner']['mm'],n['ring']['min_mm']]
cfg=dict(codes=codes,pick=args.pick,form=args.form,crop=crop,cams=cams,allowed=images,dims=sizes,index=index,gaps=gaps,
         count=count,fixture=args.fixture,stats=stats,contours=contours,proof=proof)
tpl=(root/'Web/show.html').read_text('utf8')
assert tpl.count('@@CFG@@')==1 and tpl.count('@@IMAGES@@')==1
html=tpl.replace('@@CFG@@',json.dumps(cfg,separators=(',',':'))).replace('@@IMAGES@@',json.dumps(assets,separators=(',',':'))).encode('utf8')
dest = root/'Temp/show-fixture.html' if args.fixture else root/'Delivery/基石少女-V52.7-胸扣审阅.html'
if args.verify:
    assert dest.read_bytes()==html, 'Viewer and source assets do not match'
else:
    dest.write_bytes(html)
print('VERIFIED' if args.verify else 'PACKED',dest.name,count,'renders',len(assets),'payloads',len(html),'bytes',hashlib.sha256(html).hexdigest())
print('pose counts', {p:len(k) for p,k in images.items()}, 'UV', 'uv' in index, 'contours',len(contours))
