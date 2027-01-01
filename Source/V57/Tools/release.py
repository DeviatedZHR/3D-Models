"""Consolidate the results for the exact model opened by the geometry and identity audits."""
from pathlib import Path
from hashlib import sha256
import json,sys
d=Path(__file__).resolve().parents[1]
def sha(path):
    h=sha256()
    with path.open('rb') as f:
        for v in iter(lambda:f.read(2**20),b''):h.update(v)
    return h.hexdigest()
def read(name):return json.loads((d/'Audit'/(name+'.json')).read_bytes())
def dump(name,record):(d/'Audit'/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
build=read('build-S1')
source=d.parent/'V56.1/Blender/基石少女-V56.1-R1.blend'
blend=d/'Blender/基石少女-V57-S1.blend'
parent=sha(source)
h=sha(blend)
assert h==build['sha256'] and build['source']==parent
ident=read('identity-S1')
assert ident['checks_ok'] and ident['files_sha256']['S1']==h and ident['files_sha256']['R1']==parent
inputs=read('inputs')
assert [clip['file'] for clip in build['order']]==inputs['order']
for k,v in inputs['sha256'].items():assert sha(d/'Tools'/(k+'.npz'))==v
before=read('check-before')
assert before['sha256']==parent
def contact(rows):
    return sorted({x['f'] for x in rows if any(x[key] for key in ['hits','inner','seam'])})
def measure(rows):
    return dict(n=len(rows),intersection_count=len(contact(rows)),intersection_frames=contact(rows),
        events_by_pair={k:sum(any(k in x[group] for group in ('hits','seam','inner')) for x in rows) for k in before['pairs'] if any(k in x[group] for group in ('hits','seam','inner') for x in rows)})
assert [x['f'] for x in before['frames']]==list(range(864))
assert len(before['pairs'])==len(set(before['pairs']))==307
record=dict(model=blend.name,sha256=h,parent=parent,identity=ident['checks'],pair_count=len(before['pairs']),before_0_to_863=measure(before['frames']),blocks={},clips=[])
count=0
pins=None
for label,lo,hi in [('older',0,863),('prev',870,1890),('last',1900,2447),('new',2460,3739)]:
    j=read('check-full'+label)
    assert j['sha256']==h and j['step']==1 and j['pairs']==before['pairs'] and j['fps']==24
    assert [x['f'] for x in j['frames']]==list(range(lo,hi+1))
    if pins is None:pins=j['pin_map']
    assert pins==j['pin_map'] and [len(pins[k]) for k in ('0938','0939','0940')]==[33,35,97]
    s=j['summary']
    result=measure(j['frames'])
    result.update(first=lo,last=hi,peak_weld_mm=s['pin_max_mm'],nearest_counts=s['anchors'])
    record['blocks'][label]=result
    count+=result['n']
    if label=='new':
        for clip in build['order']:
            f0,f1=clip['start'],clip['end']
            rows=[x for x in j['frames'] if f0<=x['f']<=f1]
            assert len(rows)==f1-f0+1 and f0 in j['cuts']
            c=measure(rows)
            c['no_support']=[x['f'] for x in rows if not x['L']['contact'] and not x['R']['contact']]
            c['max_median_sole_shift_mm']=max(x[side].get('slide',0) for x in rows[1:] for side in 'LR')
            c['min_shoe_z_mm']=min(x[side]['gap'] for x in rows for side in 'LR')
            record['clips'].append({**clip,**c})
record['frames']=count
record['pin_count']=sum(map(len,pins.values()))
record['peak_weld_mm']=max(max(v['peak_weld_mm'].values()) for v in record['blocks'].values())
record['intersection_frames']=sum(v['intersection_count'] for v in record['blocks'].values())
record['files']={str(f.relative_to(d)):sha(f) for f in sorted((d/'Tools').glob('*')) if f.is_file()}
assert count==3713 and len(record['clips'])==9
print(count,record['intersection_frames'],record['peak_weld_mm'],record['before_0_to_863']['intersection_count'])
for c in record['clips']: print(c['file'],c['intersection_count'],len(c['no_support']),c['max_median_sole_shift_mm'],c['min_shoe_z_mm'])
assert record['intersection_frames']==0 and record['peak_weld_mm']<0.001
val=read('check-reserve90')
vbuild=read('build-T90')
assert vbuild['source']==parent and val['sha256']==vbuild['sha256'] and val['pairs']==before['pairs']
assert [x['f']for x in val['frames']]==list(range(2460,2748))
assert all(vbuild[k]==build[k]for k in ('palm','sweep','wrists','armhole','bodice','edgeguard'))
record['separate']=dict(sha256=val['sha256'],clips=vbuild['order'],inputs=read('validation'),
    results=measure(val['frames']),weld_mm=val['summary']['pin_max_mm'],airborne=val['summary']['airborne'])
print('separate',record['separate']['results'])
assert record['separate']['results']['intersection_count']==0
a=read('shots-initial');b=read('shots-final')
assert a['objects']==b['objects'] and b['sha256']==h and len(b['samples'])==395
diff=[int(f)for f,sig in a['samples'].items()if b['samples'][f]!=sig]
assert not diff,diff[:10]
record['preview']={'compared':len(b['samples']),'source':a['sha256'],'frames_changed':diff}
if '--geometry' in sys.argv:
    dump('geometry-S1',record)
else:
    video=read('video-S1')
    assert video['sha256']==sha(d/'Review'/video['file']) and video['frames']==392 and video['fps']==24
    assert len(video['stills'])==6 and all(sha(d/'Review'/name)==v for name,v in video['stills'].items())
    keys=sorted(row for start in (0,1) for row in read('camera-S1-90-'+str(start)))
    assert [r[:2] for r in keys]==[[i,2460+i] for i in range(392)]
    record['video']=video
    old=read('video-H')
    assert old['sha256']==sha(d/'Review'/old['file']) and old['frames']==144 and old['fps']==24
    clip=read('history-wide-90')
    assert clip==read('history-part-30-90')==read('history-part-80-90')
    assert clip['sha256']==h and [r[1] for r in clip['frames']]==list(range(12,65))+list(range(115,142))+list(range(366,430))
    record['history_video']=old
    dump('release',record)
