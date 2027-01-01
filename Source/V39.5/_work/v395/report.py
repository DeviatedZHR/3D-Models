"""Compose a self-contained local review. No remote calls, no retouching."""
from pathlib import Path
import json,base64,sys,html
p=Path(__file__).resolve().parent
def rd(n):return json.loads((p/(n+'.json')).read_text('utf-8'))
def enc(f,m='image/jpeg'):return 'data:'+m+';base64,'+base64.b64encode(f.read_bytes()).decode()
def table(head,rows):
 wrap=lambda t,items:'<tr>'+''.join('<'+t+'>'+str(x)+'</'+t+'>'for x in items)+'</tr>'
 return '<div class="scroll"><table><thead>'+wrap('th',head)+'</thead><tbody>'+''.join(wrap('td',r)for r in rows)+'</tbody></table></div>'
M=rd('measures');D=M['master']['D'];B=M['master']['B'];Bcd='BCD'
facts=[('行走 · 平均腕距','38.6 cm','初转 35.5 cm'),('挥手 · 左腕轨迹长度','99.5%','相对 B 版'),('坐下 · 峰值倾角','51.8°','起身 41.9°'),('腿及内层与裙片','0 / 576','本片检测范围内命中帧')]
facts=''.join('<div><small>'+x+'</small><b>'+y+'</b><small>'+z+'</small></div>'for x,y,z in facts)
rows=[]
for name,clip,metric,u in [('行走 · 双腕平均横距','walk','wrist_sep',.1),('行走 · 左腕世界路径长','walk','wrist_arc',.1),('行走 · 骨盆垂直幅度','walk','hip',.1),('挥手 · 左腕高于肩端峰值','wave','wrist_ht',.1),('挥手 · 左腕最高世界高度','wave','wrist_top',.1),('挥手 · 左腕世界路径长','wave','wrist_arc',.1),('鞠躬 · 最大倾角','bow','chest',1),('坐下 · 最大倾角','sit','chest',1),('起身 · 最大倾角','rise','chest',1),('坐下 · 骨盆垂直幅度','sit','hip',.1),('起身 · 骨盆垂直幅度','rise','hip',.1)]:
 vals=[M[clip][k][metric]*u for k in Bcd];rows.append([name+'（'+('cm' if u==.1 else '°')+'）',*[f'{n:.2f}'for n in vals],f'{vals[2]/vals[0]*100:.1f}%'])
metrics=table(['动作与指标','B','C','D','D / B'],rows)
rows=[]
for s,h in [('wave','挥手'),('bow','鞠躬'),('sit','坐下'),('sitidle','坐稳'),('rise','起身'),('walk','行走')]:
 for q in 'CD':
  m=M[s][q]
  rows.append([h+' · '+q,*[' / '.join('%.1f'%d for d in m[k][:3]) for k in ('wrist','shoulder','elbow','pelvis')]])
motion=table(['片段 / 版本','腕','肩端','肘','骨盆'],rows)
labels={'faces':'面部 ↔ 手袖及领片¹','hair':'主发 ↔ 手袖及领片','hairInner':'主发 ↔ 内层及领颈','cuff':'阔袖 ↔ 裙襟','sleeve':'长袖 ↔ 裙襟','hands':'手及前臂 ↔ 裙襟','clasp':'双手及前臂互交','scarf':'领巾及蓝缎 ↔ 阔袖和手','skirt':'腿、袜及内层 ↔ 裙襟','lining':'白色内袖 ↔ 长袖','seat':'座垫 ↔ 腿、内层和裙襟'}
rows=[];dep=[]
for c,h in labels.items():
 g=[M['master'][z]['contact'][c]for z in Bcd]
 rows.append([h,*[f'{v[0]} / {v[1]:,}'for v in g],f'{g[2][4]/24:.2f}'])
 if any(v[2] for v in g)and c!='skirt':
  dep.append([h,*[('%.2f · F%d'%(v[2],v[3])) if v[2]else '无有效负值' for v in g]])
contacts=table(['部件','B','C','D','D 最长连续 / s'],rows)+'<p class="sub">¹ 面部仅在 F701–809 和其余指定关键帧做近头部包围筛选，主发全程检查。裙襟含蓝外套、内裙、侧裙和下摆装饰。传递至活动范围外的背面、夹层也计入。手部对象包含前臂。闭合边缘接触不必然产生可见破面。</p>'
depth=table(['局部峰值 / mm','B','C','D'],dep)
risk='阔袖对裙襟仍有 562 帧交线，最长连续约 14.1 秒。手和前臂的局部负投影峰值从 21.48 增至 24.79 mm。领巾对手袖由 B 的 140 帧增至 D 的 149 帧。扩大检测到长袖、领颈及内部层后，D 挂件组有 205 帧命中，峰值在 F1056。图案、厚度和覆盖还需要进一步协调。'
rows=[]
for k in Bcd:
 for j,side in enumerate('左右'):
  lo,n,avg,pk=M['stance'][k]['feet'][j]
  rows.append([k+' · '+side,f'{lo:.3f}',n,f'{avg:.3f}',f'{pk:.3f}'])
feet=table(['版本 / 脚','最低 Z / mm','平踩过渡数','均值 / mm 每帧','峰值 / mm 每帧'],rows)
held=[];holdframes=''
h=rd('arm/hold/guard_summary')['clips']
for k,title,ids in [('wavefull','完整挥手',[746,792]),('turnleft','左转',[728,770]),('sit32','第二组落座',[925,957]),('rise32','第二组起身',[942,951])]:
 q=h[k];fmt=lambda g:' → '.join(f'{g(q[j]):,}' for j in 'BDG')
 held.append([title,q['frames'],fmt(lambda u:u['leg_skirt']['frames']),fmt(lambda u:u['cuff_clothing']['pairs']+u['hand_clothing']['pairs'])])
 for t in ids:
  path=p/'arm/hold'/f'final_{k}_{t}.png'
  holdframes+='<figure><img alt="'+title+'" src="'+enc(path,'image/png')+'"><figcaption>'+title+' · F'+str(t)+'</figcaption></figure>'
held=table(['动作','帧数','腿裙交线帧 · B → 盲测 → 限压','手袖与裙襟交线对 · B → 盲测 → 限压'],held)
notes={'740':'抬臂经过头侧。看左肩抬升量和耳际发束。','750':'左腕回到头顶上方。肩端下移带来更大的相对腕高。局部裁切无法涵盖 C 的整条伸展手臂，切到正面看全身。','844':'鞠躬时手掌回到腹前。检查双掌与蓝缎及袖口内层。','915':'大幅前倾已保留，腰侧手和衣摆仍有交叠。','920':'屈髋与承重过渡。对比三版袖口和肩胛位置。','944':'入座后指端向前。观察腕部与大腿之间的衣层。','1000':'掌面朝下，手指局部接近裙面。袖口仍会盖住领巾。','1058':'起身最拥挤的区间。前后两帧附近仍有手指和领巾相交。','1065':'重心已向脚掌移动。转到侧面查看 B、D 的前倾幅度。','1192':'检查后摆手的可见性、外套侧片和双腕间距。'}
pics=json.dumps({t+r:enc(p/'boards'/(t+r+'.jpg')) for t in notes for r in 'FSQX'},separators=(',',':'))
repeat0=rd('replay_verify');repeat=f"用独立目录从 B、C 和缓存重新生成工程。21 个时刻检查 {len(repeat0['objects'])} 件对象、每帧 {repeat0['vertices_per_frame']:,} 个顶点，最大差 {repeat0['max_world_mm']:.6f} mm，图像、面序、UV 和材质分区一致。"
video=enc(p/'BCD.mp4','video/mp4')if 'test'not in sys.argv else ''
poster=enc(p/'boards/750F.jpg');series=json.dumps(rd('series'),separators=(',',':'));notes=json.dumps(notes,ensure_ascii=False)
src=''.join((p/f).read_text('utf8')for f in ('review.template','review.tail'))
for k in ['facts','metrics','motion','contacts','risk','depth','feet','held','holdframes','repeat','notes','series','pics','poster','video']:
 src=src.replace('@@'+k+'@@',locals()[k])
assert '@@'not in src
(p/('preview.html'if 'test'in sys.argv else 'index.html')).write_text(src,'utf8')
print('HTML bytes',len(src))
