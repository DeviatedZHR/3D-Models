from pathlib import Path
from base64 import b64encode
import sys
p=Path(__file__).resolve().parent
def read(n):
 return (p/n).read_text(encoding='utf-8-sig')
iris=read('iris.glsl').replace('0.58200002,0.64499998,0.79299998','0.53,0.57,0.76').replace('0.62300003,0.85500002,q.y','0.57,0.845,q.y')
frag=read('scene.frag').replace('@IRIS@',iris).replace('@SHADOW@',read('../../shared/v30/web/exporter/shadow.glsl'))
html=read('screen.html').replace('@VERT@',read('scene.vert')).replace('@FRAG@',frag).replace('@META@',read('metadata.json')).replace('@CHECK@',sys.argv[1] if len(sys.argv)>1 else '')
data=''
for name,file in [('t1','1.png'),('t2','2.png'),('t3','3.png'),('mesh','data.gz')]:
 bb=(p/file).read_bytes()
 print(file,len(bb),bb[:8])
 data+=f'<script id="{name}" type="application/octet-stream">{b64encode(bb).decode("ascii")}</script>\n'
out=p/('check.html' if len(sys.argv)>1 else 'view.html')
out.write_text(html.replace('@ASSETS@',data),encoding='utf8')
print(out,out.stat().st_size)
