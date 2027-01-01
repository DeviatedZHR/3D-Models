"""Summarise browser measurements, embed unchanged side-by-side renders."""
from pathlib import Path
import csv,json,base64,html,statistics
P=Path(__file__).resolve().parent
def read(id):return json.loads((P/(id+'.json')).read_bytes())
def save(id,data):(P/(id+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
def table(id,head,rows):
 with (P/(id+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(head);w.writerows(rows)
def seams():
 s=read('sweep')
 table('WebGL-缝边',s['columns'],s['records'])
 table('WebGL-附加',s['columns'][:6],s['interpolated'])
 def stats(group):
    rows=group
    series=[list(c) for c in zip(*rows)]
    return dict(frames=len(rows),max_mm=[max(c)for c in series[2:]],alarmFrames=[sum(x>1 for x in c)for c in series[2:]],worst=[rows[c.index(max(c))][1]for c in series[2:]])
 out={key:s[key] for key in ['checked','gpuChecks','interactive','subframes','disagreements','first']}
 out['columns']=s['columns'][2:]
 out['clips']={id:stats([r for r in s['records']if r[0]==id])for id in dict.fromkeys(r[0]for r in s['records'])}
 out['union']=stats(s['records'])
 out['other']=stats(s['interpolated'])
 out['wave']=stats([r for r in s['records']if r[0]=='history'and 719<=r[1]<=784])
 out['f749']=next(r for r in s['records']if r[:2]==['history',749])
 save('browser',out)
 return out
def visibility():
 raw=[read(x)for x in ('priorA','priorB','mask','proof')]
 rows=[r for blob in raw for r in blob['logs']]
 table('WebGL-八向体表',raw[0]['cols'],rows)
 result={}
 for id in dict.fromkeys(r[1] for r in rows):
  result[id]={}
  for tag in ['V49','V50']:
    block=[r for r in rows if r[0]==tag and r[1]==id]
    assert len(block)%8==0
    frames=[block[i:i+8]for i in range(0,len(block),8)]
    sums=[[sum(c)for c in list(zip(*f))[4:7]] for f in frames]
    assert all(len(set(r[2] for r in f))==1 and [r[3]for r in f]==list(range(8))for f in frames)
    score=[x[0]+x[1]for x in sums]
    frames_index=[f[0][2]for f in frames]
    worst_index=score.index(max(score))
    result[id][tag]=dict(first=frames_index[0],last=frames_index[-1],frames=len(frames),eight_view_total=sum(score),
      peak=max(score),worst=frames_index[worst_index],worst_angle=raw[0]['views'][max(frames[worst_index],key=lambda r:r[4]+r[5])[3]],
      any_pixel_frames=sum(v>0 for v in score),p95=sorted(score)[int(len(score)*.95)],parts=[sum(c)for c in zip(*sums)])
 save('exposure',result)
 return result
def embed(name):
 img=P/'Stills'/(name+'.jpg')
 return 'data:image/jpeg;base64,'+base64.b64encode(img.read_bytes()).decode()
def report():
 b=seams();e=visibility()
 settings=read('new');ref=read('ref')
 assert [{k:r[k]for k in ('key','cam','w','h','f')}for r in settings['records']]==[{k:r[k]for k in ('key','cam','w','h','f')}for r in ref['records']]
 assert all(settings['settings'][k]==v for k,v in ref['settings'].items())
 def pic(k,cap):
   return '<figure><img loading="lazy" src="'+embed(k)+'" alt="'+html.escape(cap)+'"><figcaption>'+cap+'</figcaption></figure>'
 def pairs(name,title,caption=''):
   return '<article><h3>'+title+'</h3><div class="grid">'+pic('ref-'+name,'V49')+pic('new-'+name,'V50')+'</div><p>'+caption+'</p></article>'
 def gallery():
   data=['<h3>逐段峰值复查</h3><p>每段先按 V50 八个方向体表像素总和找峰值帧，再取该帧中信号最强的视角，以相同参数复拍两版原材质近景。数值为水平旋转与俯仰角。</p>']
   for key,row in e.items():
     f=row['V50']['worst']
     yaw,pitch=row['V50']['worst_angle']
     data.append(f'<article><h3>{aliases[key]} · F{f:03d} · {yaw}° / {pitch}°</h3><div class="grid">'+pic('peak-V49-'+key,'V49')+pic('peak-V50-'+key,'V50')+'</div></article>')
   data.append('<h3 style="margin-top:42px">多角度补查</h3><p>按正面、左右侧、背面、斜前俯视和斜后仰视顺序排列。</p>')
   for key,label in [('overhead','双腕过头 · F029'),('guide','跨身引导 · F029'),('left','左转 · F041'),('squat','深蹲 · F036'),('seat','坐下 · F064'),('rise','起身 · F140')]:
     data.append('<article><h3>'+label+'</h3>'+pic('detail-'+key,'V50')+'</article>')
   return ''.join(data)
 aliases={'wave':'挥手','overhead':'过头','guide':'引导','left':'左转','squat':'深蹲','seat':'坐下','rise':'起身'}
 tr=''
 for id,row in e.items():
   a,c=row['V49'],row['V50']
   score=c['eight_view_total']; old=a['eight_view_total']
   cls='better' if score<old else 'worse'
   tr+=f"""<tr><th>{aliases[id]}</th><td>{a['frames']}</td><td>{old:,}</td><td class="{cls}">{score:,}</td><td>{c['any_pixel_frames']}</td><td>F{c['worst']:03d}</td></tr>"""
 p=P/'layout.html'
 out=p.read_text('utf8')
 data={'@HERO':pairs('wave-side','左腋下 · F749 正侧面')+pairs('wave-front','举臂侧与放下侧 · F749 正面')+pairs('wave-three','左肩 · F749 斜前 45°'),
   '@FABRIC':pairs('front','F719 · 正面')+pairs('back','F719 · 背面')+pairs('albedo','外衣基础色 · 高清图集','仅 K10、K19、K12、K13、K54 跳过光照。头发、五官和其余衣装沿用原始材质。')+pairs('high','原光照 · 高清图集')+pairs('standard','原光照 · 标准图集'),
   '@INSIDE':pairs('top','领口 · F719 俯视 57°')+pairs('low','腰侧 · F719 仰视 37°')+''.join(pairs('inner-'+k,'白色内搭 · F719 '+cap) for k,cap in [('front','正面'),('profile','左侧'),('back','背面')])+pairs('chest-front','历史 F1206 · 高形变复查','立领上侧仍有体表露出。下沿衔接与领口镂空应分别判断。')+pairs('chest-back','历史 F1206 · 后颈'),
   '@TABLE':tr,'@GALLERY':gallery(),'@BASE':f"{b['f749'][6]:.2f}",'@GAP':f"{b['union']['max_mm'][2]:.4f}",
   '@MOST':f"{b['union']['max_mm'][3]:.5f}",'@OLD':str(b['first']['prior']['triangles']),'@NEW':str(b['first']['native']['triangles']),
   '@CHECKED':str(b['checked']),'@MORE':str(b['other']['frames']),'@DRAWS':str(b['first']['native']['calls']),
   '@SUMMARY':(P/'observations.txt').read_text('utf-8-sig').strip()}
 for k,v in data.items():
   assert k in out,k
   out=out.replace(k,v)
 (P/'基石少女-V50-服装同帧复核.html').write_text(out,'utf8')
if __name__=='__main__':report()

