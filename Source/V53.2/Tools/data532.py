from pathlib import Path
import base64,sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';V=R/'Review';O=R/'Delivery';A=R/'Audit'
orig=['R0','R1'];keys=orig+['D','X']
def rd(name):return json.loads((A/(name+'.json')).read_bytes())
def enc(p):
 b=p.read_bytes()
 assert b[:4]==b'RIFF' and int.from_bytes(b[4:8],'little')+8==len(b),p
 return base64.b64encode(b).decode('ascii')
def main():
 pics={};data={};m=rd('profile');data['profile']=m;data['metrics']=rd('benchmark')['models']
 data['slv']=rd('slv532')['models'];data['body']=rd('body532')['models'];data['guide']=rd('guide532')
 data['area']=rd('area532');data['flank']=rd('flank')
 data['errors']={k:{t:float(abs(np.array(m[k])[:,1:]-np.array(m[t])[:,1:]).mean()) for t in 'DX'}for k in keys}
 data['shoulders']=rd('shoulders');data['sections']=rd('sections')['models'];data['opening']=rd('opening')
 data['stretch']=rd('stretch')['native']
 data['neck']=rd('ref532')['models'];data['hits']={k:rd('hits'+k)['summary'] for k in orig}
 data['film']={k:{t:a[t] for t in ['torso','lower']} for k,a in rd('film532')['models'].items()}
 assert len(data['film'])==4
 def add(folder,name):
  p=V/folder/(name+'.webp')
  if not p.exists() and 'test'in sys.argv and name.startswith('R1-'):return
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
 data['iso']=rd('layers532')
 for k in orig:
  for tag in data['iso']['parts']:
   for i in data['iso']['frames']:add('Study',f'{k}-iso{tag}_{i}')
 for tag in ['cross','elbow']:
  data[tag]=rd(tag+'532')
  for k in orig:
   for i in range(11):add('Study',f'{k}-{tag}{i}')
 for number in (74,291,378):add('Studio','video6-'+str(number))
 for tag in ['Old','Gray','EV','Cycles']:add('Studio',tag+'Preview')
 template=(R/'Tools/view532.html').read_text(encoding='utf8')
 template=template.replace('__SECTIONS__','\n'.join((R/'Tools'/n).read_text('utf8')for n in ('sections532.js','detail532.js','extension532.js','layers532.js','compare532.js')))
 template=template.replace('__GLB__',base64.b64encode((T/'show532.glb').read_bytes()).decode('ascii'))
 template=template.replace('__PLATE__',base64.b64encode((O/'基石少女-V53.2-裙摆与袖线.png').read_bytes()).decode('ascii'))
 raw=template.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)).replace('__PICS__',json.dumps(pics,separators=(',',':')))
 dest=T/'interactive-test.html'
 dest.write_text(raw,encoding='utf8')
 if 'test'not in sys.argv:
  assert len(pics)==2411,len(pics)
  page=O/'基石少女-V53.2-衣褶与动作对比.html'
  page.write_bytes(dest.read_bytes())
 print(len(pics),dest.stat().st_size)
if __name__=='__main__':main()
