from pathlib import Path
import sys,base64,json
D=Path(__file__).resolve().parents[1];T=D/'Temp';R=D/'Review';P=D/'Pattern'
key=sys.argv[1]
if key.startswith('layers'):
 a=key[7:];files=[f'step{k}-{a}'for k in range(3)]+['V52-'+a]
elif key=='overview':files=['ref-0','E2-0','V52-0','E2-z35','V52-z35','E2-z180','V52-z180']
elif key=='detail':files=['layers-0','V52-z0','V52-z-35','V52-z180','V52-35']
else:files=sys.argv[2:]
assets={fn:'data:image/webp;base64,'+base64.b64encode((R/(fn+'.webp')).read_bytes()).decode('ascii') for fn in files}
s=(P/'boards.js').read_text('utf8')
h='<!doctype html><meta charset=utf-8><body><script>const data='+json.dumps(assets)+', key="'+key+'";\n'+s+'\n</script></body>'
(T/(key+'.html')).write_text(h,'utf8')
