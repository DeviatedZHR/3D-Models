from pathlib import Path
import base64,sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';V=R/'Review';O=R/'Delivery';A=R/'Audit'
orig=['S0','S1'];keys=orig+['D','X']
def rd(name):return json.loads((A/(name+'.json')).read_bytes())
def enc(p):
 b=p.read_bytes()
 assert b[:4]==b'RIFF' and int.from_bytes(b[4:8],'little')+8==len(b),p
 return base64.b64encode(b).decode('ascii')
def main():
 pics={};data={};m=rd('profile');data['profile']=m;data['metrics']=rd('benchmark')['models']
 data['slv']=rd('slv533')['models'];data['body']=rd('body533')['models'];data['guide']=rd('guide533')
 data['area']=rd('area533');data['flank']=rd('flank')
 data['errors']={k:{t:float(abs(np.array(m[k])[:,1:]-np.array(m[t])[:,1:]).mean()) for t in 'DX'}for k in keys}
 data['shoulders']=rd('shoulders');data['sections']=rd('sections')['models'];data['opening']=rd('opening')
 data['stretch']=rd('stretch')['native']
 data['neck']=rd('ref533')['models'];data['hits']={k:rd('hits'+k)['summary'] for k in orig}
 data['film']={k:{t:a[t] for t in ['torso','lower']} for k,a in rd('film533')['models'].items()}
 assert len(data['film'])==4
 def add(folder,name):
  p=V/folder/(name+'.webp')
  if not p.exists() and 'test'in sys.argv and name.startswith('S1-'):return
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
  for j in range(1,171):add('Film',k+'-'+str(j));add('Film',k+'G-'+str(j))
  if k in orig:
   for j in range(1,171):add('Film',k+'Z-'+str(j));add('Film',k+'W-'+str(j))
 for k in orig:
  for i in (2,):
   for ang in [0,45,90]:add('Studio',f'{k}-H{i}_{ang}')
 for k in keys:
  add('Study',k+'-hot37')
  for i in range(5 if k in 'DX' else 7):add('Study',k+'-detail'+str(i))
  if k in orig:
   for i in range(5):add('Studio',k+'-cut'+str(i))
 data['iso']=rd('layers533')
 for k in orig:
  for tag in data['iso']['parts']:
   for i in data['iso']['frames']:add('Study',f'{k}-iso{tag}_{i}')
 for tag in ['cross','elbow']:
  data[tag]=rd(tag+'532')
  for k in orig:
   for i in range(11):add('Study',f'{k}-{tag}{i}')
 for number in (74,291,378):add('Studio','video6-'+str(number))
 for tag in ['Old','Gray','EV','Cycles']:add('Studio',tag+'Preview')
 data['anatomy']=rd('anatomy533')
 for idx,part in enumerate(data['anatomy']):
  for k in ('S0','S1','M',part['ref']):
   if k:add('Study',f'{k}-an{idx}')
 for k in orig:
  for j in range(1,171):add('Film',k+'B-'+str(j))
 for k in ('Base','M1'):
  for item in ['Body','Fold','White','Sleeve','Blue']:add('Studio','S1-'+k+item)
 template=(R/'Tools/view533.html').read_text(encoding='utf8')
 template=template.replace('__SECTIONS__','\n'.join((R/'Tools'/n).read_text('utf8')for n in ('sections533.js','detail533.js','extension533.js','layers533.js','compare533.js','anatomy533.js','grade54.js')))
 template=template.replace('__GLB__',base64.b64encode((T/'show533.glb').read_bytes()).decode('ascii'))
 template=template.replace('__PLATE__',base64.b64encode((O/'基石少女-V53.3-裙摆与袖线.png').read_bytes()).decode('ascii'))
 raw=template.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)).replace('__PICS__',json.dumps(pics,separators=(',',':')))
 dest=T/'interactive-test.html'
 dest.write_text(raw,encoding='utf8')
 if 'test'not in sys.argv:
  assert len(pics)==2411+63+340+10,len(pics)
  page=O/'基石少女-V53.3-全身精修与动作对比.html'
  page.write_bytes(dest.read_bytes())
 print(len(pics),dest.stat().st_size)
if __name__=='__main__':main()
