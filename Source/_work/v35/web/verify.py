from pathlib import Path
import json,hashlib,re,base64,gzip
from PIL import Image
p=Path(__file__).resolve().parent
meta=json.loads((p/'metadata.json').read_text('utf8'))
html=(p/'view.html').read_text('utf8')
sha=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
assert sha('../master.blend')==meta['hash']=='060c8b883d74b38fd85af72605edb2e505e27031b20687d7617d54e356a82ca3'
assert 'http://' not in html and 'https://' not in html
for n,path in [('t1','1.png'),('t2','2.png'),('t3','3.png'),('mesh','data.gz')]:
 b=base64.b64decode(re.search(f'<script id="{n}" type="application/octet-stream">([^<]+)</script>',html)[1],validate=True)
 assert b==(p/path).read_bytes()
assert len(gzip.decompress(b))==meta['verts']*24+meta['faces']*12
report=json.loads((p/'log.json').read_text('utf8'))
labels={k:[r[:2]+r[-2:] for r in report if r[0].startswith(k)] for k in ('35 · 肩缝','35 · 安全裤','银发 · 11','手掌与前臂')}
assert all(labels[k] for k in labels)
compare=(p/'comparison.html').read_text('utf8')
assert 'http://' not in compare and 'https://' not in compare
qa={n:list(Image.open(p/(n+'.png')).size) for n in ('full','face','right','torso','back','wing','side','figure','socks')}
info=dict(model_sha256=meta['hash'],preview_sha256=sha('view.html'),comparison_sha256=sha('comparison.html'),vertices=meta['verts'],triangles=meta['faces'],embedded_maps={n:list(Image.open(p/n).size) for n in ('1.png','2.png','3.png')},areas=labels,renderer='Edge WebGL 2 / SwiftShader',captures=qa)
(p/'webQA.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
print(info['preview_sha256'],info['vertices'],info['triangles'],qa)

