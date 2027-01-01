from pathlib import Path
import base64,json,hashlib,zipfile,shutil
M=Path(__file__).resolve().parents[1];t=M/'Temp';s=t/'sealed';A=M.parent/'基石少女-V54.1-定档'
def read(p):return json.loads(p.read_text('utf8'))
m=read(s/'metrics.json');h=m['hash'];dir=t/('render_'+h[:8]);sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert h==sha(next(A.glob('*.blend')))==read(s/'pre/isolated.json')['sha256']
raw=[];vis=read(s/'vis541.json')
for i in range(4):
 j=read(s/f'B1sub{i}.json');assert h==j['sha'] and len(j['issues'])==0
 raw+=j['rows']
assert sorted(q['frame'] for q in raw)==[i/8 for i in range(1369)]==[q['frame'] for q in vis['rows']] and vis['total']==0
post=read(s/'post/isolated.json');assert post['archive_portability_pass'] and all(post['comparison'].values())
def enc(p,mime='webp'):
 assert p.is_file(),p
 return 'data:image/'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
imgs={}
for c in ['A1','B1','S','D','X']:
 d=dir if c=='S' else M/'Review'
 for name in ['m'+str(i)for i in range(172)]+['v'+str(j)for j in range(0,360,45)]:
  imgs[c+name]=enc(d/(c+'-'+name+'.webp'))
parts=['hair','hairside','look','tie','bar','opening','lapel','ribbon','hemlift','hemcross','inner','weave','weave2','wings','raised']
for n in parts:
 imgs['S'+n]=enc(dir/('S-'+n+'.webp'))
 old=t/('render_43b210b8/B1-'+n+'.webp')
 imgs['B1'+n]=enc(old if old.exists() else M/'Review'/('B1-'+n+'.webp'))
for tag in ['ridge','wire','tie']:imgs[tag+'Plate']=enc(t/(tag+'Plate.png'),'png')
p=(M/'Tools/sealTemplate.html').read_text('utf8')
p=p.replace('$$images',json.dumps(imgs)).replace('$$metrics',json.dumps(m,ensure_ascii=False)).replace('$$sha',h)
(A/'基石少女-V54.1-动作与定档验收.html').write_text(p,'utf8')
print(len(imgs),len(p),len(raw),len(raw[0]),vis['rays'],{k:max(d[k]for d in raw) for k in raw[0]if 'gap_mm' in k})
