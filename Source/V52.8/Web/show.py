"""Static, source-byte-preserving offline viewer. --fixture is for local QA only."""
from pathlib import Path
import argparse, base64, hashlib, json, re, struct, xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('--fixture',action='store_true')
ap.add_argument('--verify',action='store_true')
ap.add_argument('--pick',choices=['C1','C2','C3'],default='C2')
ap.add_argument('--form',choices=['D1','D2','D3'],default='D2')
args = ap.parse_args()
base = root.parent/'V52.7' if args.fixture else root
codes = 'H0 R2 C1 C2 C3 D1 D2 D3'.split()
proxy = dict(zip(codes,'H0 R2 Q1 Q2 Q3 R1 R2 R3'.split())) if args.fixture else {c:c for c in codes}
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
        assert len(data)==int.from_bytes(data[4:8],'little')+8 and len(data)>1000,path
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
        standin=pose
        paths={a:base/'Review'/f'{standin}{proxy[c]}-{a}.webp' for a in angles}
        if pose=='B' and (c=='H0' and not any(p.exists() for p in paths.values())):
            continue
        for a,p in paths.items():add(pose+c+'-'+a,p)
        images[pose].append(c)
    for a in angles:
        assert len({sizes[pose+c+'-'+a] for c in images[pose]})<=1,(pose,a)
if not images['B']:
    del images['B'],cams['B']
shared_count=len(index)
extras={}
for c in codes:
    for a in ['side','-35','180','macro','crown']:
        if a in cams['R']:continue
        p=base/'Review'/f'R{proxy[c]}-{a}.webp'
        if p.exists():
            add('R'+c+'-'+a,p)
            extras.setdefault(c,[]).append(a)
count=len(index)
parts_count=0
angles=['0','45','90','135','180','225','270','315','gray0','gray90']
sim=['detail','r45','r90','l45','detail','r45','l90','l45','detail','r90']
for view,demo in zip(angles,sim):
    for c in codes:
        path = base/'Review'/f'R{proxy[c]}-{demo}.webp' if args.fixture else base/'Parts'/f'{c}-{view}.webp'
        add('I'+c+'-'+view,path)
        parts_count+=1
    assert len({sizes['I'+c+'-'+view] for c in codes})==1,view
add('explode',base/'Review'/'RR2-match.webp' if args.fixture else base/'Parts'/'D2-explode.webp')
for k,desc,fixture in [('fit','弧度剖面','贴合剖面'),('shape','厚度剖面','造型剖面'),('profile','侧影与曲率','银饰与纹路')]:
    path=base/'Delivery'/('基石少女-'+('V52.7-'+fixture if args.fixture else 'V52.8-'+desc)+'.png')
    if k!='profile' or path.exists():add(k,path)
add('ref',base/'References/ref6.png')
assert sizes['ref']==(1280,1707) and sizes['RR2-match']==(1440,1140)
crop=[38,947,960,760]
stats,contours={},{}
projection=base/'Audit/projection.json'
if projection.is_file():
    data=json.loads(projection.read_bytes())
    assert data.get('crop',crop)==crop
    for c in codes:
        key='R'+proxy[c]
        row=data.get('stats',{}).get(key,{})
        if 'ratio' in row and 'white_field_px' in row:
            stats[c]={k:round(float(row[k]),6) for k in ['ratio','white_field_px','areaVsH0','width'] if k in row}
        contour=data.get('paths',{}).get(key,'')
        if re.fullmatch(r'[MmLlHhVvCcSsQqTtAaZz0-9\.eE\s\,\-\+]+',contour):
            contours[c]=contour
gaps,sections,posed={},{},{}
sec=root/('Temp/section-readings.json' if args.fixture else 'Audit/sections.json')
build=root/'Audit/build.json'
if sec.is_file():
    info=json.loads(sec.read_bytes())
    if not args.fixture:
        assert info.get('chosen',args.pick)==args.pick, 'Section figures do not match the selected C model'
        if build.exists():assert info['sha256']==json.loads(build.read_bytes())['sha256'],'Section/source mismatch'
    for c,row in info['cases'].items():
        if c not in codes or c=='H0':continue
        n,sp=row['nearest'],row['samples']
        gaps[c]=[row['top']['crown_inner'],sp['middle']['seat_inner'],sp['loop']['base_inner'],
                 n['tip']['inner']['mm'],n['base']['inner']['mm'],n['ring']['inner']['mm'],n['ring']['min_mm']]
        for pose in cams:
            probe=n if pose=='R' else info.get('other_poses',{}).get(pose+c)
            if probe and all(k in probe for k in ['tip','ring','padL','padR','beam']):
                posed[pose+c]=[probe['tip']['inner']['mm'],probe['ring']['inner']['mm'],probe['ring']['min_mm'],
                               probe['padL']['min_mm'],probe['padR']['min_mm'],probe['beam']['min_mm']]
metal=root/('Temp/section-metal-data.json' if args.fixture else 'Audit/sections-metal.json')
if metal.is_file():
    data=json.loads(metal.read_bytes())
    if not args.fixture:
        assert data.get('chosen',args.pick)==args.pick
        if build.exists():assert data['sha256']==json.loads(build.read_bytes())['sha256']
    for c,row in data['cases'].items():
        a=row['crown']
        sections[c]=[a['back']['tilt_deg'],a['front']['peak_mm'],a['back']['peak_abs_mm'],a['thickness_mm'],
                     row['wing']['thickness_mm'],(row.get('rim') or {}).get('thickness_mm')]
cfg=dict(codes=codes,pick=args.pick,form=args.form,crop=crop,cams=cams,allowed=images,dims=sizes,index=index,gaps=gaps,
         count=count,posed=posed,extras=extras,sharedCount=shared_count,partsCount=parts_count+1,fixture=args.fixture,stats=stats,contours=contours,sections=sections)
tpl=(root/'Web/show.html').read_text('utf8')
assert tpl.count('@@CFG@@')==1 and tpl.count('@@IMAGES@@')==1
html=tpl.replace('@@CFG@@',json.dumps(cfg,separators=(',',':'))).replace('@@IMAGES@@',json.dumps(assets,separators=(',',':'))).encode('utf8')
dest=root/'Temp/show-fixture.html' if args.fixture else root/'Delivery/基石少女-V52.8-胸扣审阅.html'
if args.verify:assert dest.read_bytes()==html,'Viewer and source assets do not match'
else:dest.write_bytes(html)
print('VERIFIED' if args.verify else 'PACKED',dest.name,count,'outfit renders',cfg['partsCount'],'part renders',len(assets),'payloads',len(html),'bytes',hashlib.sha256(html).hexdigest())
print('pose counts', {p:len(k) for p,k in images.items()}, 'contours',len(contours))
