"""Before combining the two renders, ensure only the late portrait camera moves."""
import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1]
a=p/'Audit'
def load(n):return json.loads((a/(n+'.json')).read_bytes())
earlier=load('firstcut/build-U1');final=load('build-U1b')
assert [k for k in earlier if earlier[k]!=final[k]]==['sha256']
before=load('firstcut/scan-U1');after=load('scan-U1b')
assert len(before)==len(after)==528
changed=[]
for f,prior in before.items():
 later=after[f]
 assert prior['cams']['full']==later['cams']['full']
 assert prior['keys']==later['keys'] and prior['focus']==later['focus'] and prior['eye']==later['eye']
 if prior['cams']['face']!=later['cams']['face']:changed.append(int(f))
retake=list(range(4758,4837))
assert changed and not set(changed)-set(retake)
passed=load('identity59-U1')
assert passed['files_sha256']['U1']==final['sha256'] and passed['checks_ok']
geo1=load('firstcut/check-U1');geo2=load('check-U1b')
assert geo1['sha256']==earlier['sha256'] and geo2['sha256']==final['sha256']
differ=[]
for x,y in zip(geo1['frames'],geo2['frames']):
 if x!=y:differ.append(x['f'])
assert not differ,differ[:8]
proof=load('framing')
assert proof['source']==final['sha256'] and min(min(v['pixels']) for v in proof['minimum'].values())>0
print('Plate and body tracks identical. Portrait changed',len(changed),min(changed),max(changed))
for f in retake:
 q=p/'Temp/retake'/('face'+str(f));j=json.loads(q.with_suffix('.json').read_bytes())
 assert j['frame']==f and j['source']==final['sha256']
 assert j['sha']==hashlib.sha256(q.with_suffix('.png').read_bytes()).hexdigest()
 assert j['quality']==80 and j['samples']==5
record=dict(initial=earlier['sha256'],final=final['sha256'],change='Camera framing only. All body contact records, face samples, head references, performance inputs and full-body camera poses identical.',changed_face_cameras=changed,second_pass_face=retake)
(a/'passes.json').write_text(json.dumps(record,indent=1),'utf8')
