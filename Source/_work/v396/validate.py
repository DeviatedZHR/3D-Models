from pathlib import Path
import base64,subprocess as sp,re,json,hashlib
p=Path(__file__).resolve().parent
html=(p/'index.html').read_text('utf8')
assert not any(key in html for key in ['@shots','@trace','@held','@rows','@extra','@js','base64,@'])
script=html.split('<script>')[1].split('</script>')[0]
sp.run(['node','--check','-'],input=script.encode('utf8'),check=True)
d=re.findall('data:video/mp4;base64,([^"]+)',html)
assert len(d)==2
for x,n in zip(d,['main','layers']):assert base64.b64decode(x)==(p/(n+'.mp4')).read_bytes()
assert html.count('data:image/png;base64,')==10
j=json.loads(script.split('const A=')[1].split(', M=')[0]);assert len(j)==48
for k,x in j.items():assert base64.b64decode(x)==(p/'boards'/(k+'.jpg')).read_bytes()
assert max(json.loads((p/'framecheck.json').read_text())['peak_rgb_mae'])<7
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert sha(p/'final.blend')==json.loads((p/'shoulder/endcheck_summary.json').read_text())['sha256']
print('Checked index, script, videos, 48 boards and re-opened project digest.',len(html))
