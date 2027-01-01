from bundle import *
from play import names
d=site/'offline';d.mkdir(exist_ok=True)
def chunk(name,files):
 (d/(name+'.js')).write_text(wrap(files)+';','utf-8')
chunk('core',payload())
for tag,files in [('faces',['FaceOriginal.png','FaceTemp.png']),('hd',['Material_upper_body-hd.webp','Material_lower_body-hd.webp']),('legacy',['legacy.json','mesh.gz']),('full',['full.gz','full.json','full-contact.gz','turn.gz','turn.json','turn-contact.gz'])]:
 chunk(tag,{f:base64.b64encode((site/'assets'/f).read_bytes()).decode() for f in files})
(d/'boot.js').write_text(script(code(names+['main'])),'utf8')
