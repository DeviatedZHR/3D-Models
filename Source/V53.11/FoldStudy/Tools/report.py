from pathlib import Path
import base64,json,sys
sys.path.insert(0,str(Path(__file__).parent))
import profileUI
R=Path(__file__).resolve().parents[1]
def read(n):return json.loads((R/'Audit'/(n+'.json')).read_text('utf8'))
raw=(R/'Tools/page.html').read_text('utf8')
assets={}
for p in (R/'Review').glob('Y*.webp'):
 if p.stem.startswith('Y4-') and not p.stem.startswith('Y4-d'):continue
 assets[p.stem]='data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode()
assert not read('Y5sub')['issues'] and len(read('Y5sub')['rows'])==389 and not read('Y5')['issues']
stats={k:read(k+'sections')['stats']for k in ['Y3','Y5','X']}
s=raw.replace('__PROFILE__',profileUI.html()).replace('__MET__',json.dumps(stats)).replace('__DATA__',json.dumps(read('quality'))).replace('__IMG__',json.dumps(assets))
for dest in ['Temp/model.html','Delivery/基石少女-V53.11-髋前与裙幅复核.html']:(R/dest).write_text(s,'utf8')
print(len(assets),len(s))
