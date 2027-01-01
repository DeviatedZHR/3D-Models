from pathlib import Path
import base64,sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';V=R/'Review';O=R/'Delivery';A=R/'Audit'
orig=['A0','A1','A2','A3'];keys=orig+['D','X']
def rd(name):return json.loads((A/(name+'.json')).read_bytes())
def enc(p):
 b=p.read_bytes()
 assert b[:4]==b'RIFF' and int.from_bytes(b[4:8],'little')+8==len(b),p
 return base64.b64encode(b).decode('ascii')
def main():
 pics={};data={};m=rd('profile');data['profile']=m;data['metrics']=rd('benchmark')['models']
 data['errors']={k:{t:float(abs(np.array(m[k])[:,1:]-np.array(m[t])[:,1:]).mean()) for t in 'DX'}for k in keys}
 data['head']={'H'+str(i):h for i,h in enumerate(rd('build')['A2']['head'].values())}
 data['hits']={k:rd('hits'+k)['summary'] for k in orig}
 data['film']={k:{t:a[t] for t in ['torso','lower']} for k,a in rd('film14')['models'].items()}
 assert len(data['film'])==6
 def add(folder,name):
  p=V/folder/(name+'.webp')
  if not p.exists() and 'test'in sys.argv and name.startswith('A3-'):return
  pics[name]=enc(p)
 for k in keys:
  for ang in range(0,360,45):
   if k in orig:
    add('Studio',k+'-natural'+str(ang))
    for part in ['body','clay']:add('Study',k+'-relax'+part+str(ang))
   else:
    for tag in ['wear','clay']:add('Study',k+'-'+tag+str(ang))
  if k in orig:
   for ang in (0,45,90,180):
    add('Studio',k+'-sleeve171_'+str(ang))
    for i in range(4):add('Study',f'{k}-layer{i}_{ang}')
  for tag in ['sh','ax','arm','waist']+(['neck','hem','pin','knee','hand']if k in orig else []):add('Study',k+'-wire'+tag)
  for j in range(1,171):add('Film',k+'-'+str(j))
 for i in range(4):
  for ang in [0,90]:add('Studio',f'A2-H{i}_{ang}')
 template=(R/'Tools/view14.html').read_text(encoding='utf8')
 template=template.replace('__GLB__',base64.b64encode((T/'show14.glb').read_bytes()).decode('ascii'))
 raw=template.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)).replace('__PICS__',json.dumps(pics,separators=(',',':')))
 dest=T/'interactive-test.html'
 dest.write_text(raw,encoding='utf8')
 if 'test'not in sys.argv:
  assert len(pics)==1280,len(pics)
  page=O/'基石少女-V52.14-肩袖试装.html'
  page.write_bytes(dest.read_bytes())
 print(len(pics),dest.stat().st_size)
if __name__=='__main__':main()
